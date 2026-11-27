"""หน้าตั้งค่าของ Mine PO Spend Dashboard ในระบบ Stock (ไม่ต้องเข้า Django admin)

- จับคู่กลุ่มสินค้า → ประเภทค่าใช้จ่าย
- ราคาน้ำมันตลาดรายเดือน (ดีเซล B7) กรอก/แก้เอง หรือกลับไปใช้ค่าเฉลี่ยจากราคาที่ดึงรายวัน

ใช้ได้เฉพาะ superuser และกลุ่ม POSpend
"""

import datetime
from decimal import Decimal, InvalidOperation

from django.db import transaction

from django.db.models.functions import Left, Upper

from stock.models import (
    Category,
    MarketOilPriceDaily,
    MarketOilPriceMonthly,
    PoSpendType,
    PoSpendTypeCategory,
    PoSpendTypePrefix,
    Product,
)
from stock.oil_price import product_name, recompute_month
from stock.po_spend_summary import PREFIX_LENGTH

PO_SPEND_GROUP = 'POSpend'


def can_manage_po_spend(user):
    return bool(user and user.is_authenticated) and (
        user.is_superuser or user.groups.filter(name=PO_SPEND_GROUP).exists()
    )


# ---------------------------------------------------------- จับคู่กลุ่มสินค้า


def mapping_rows():
    """ทุกกลุ่มสินค้าพร้อมประเภทที่จับคู่ไว้ (กลุ่มที่เพิ่มทีหลังสร้างแถวให้ก่อน)"""
    missing = Category.objects.filter(po_spend_type_map__isnull=True)
    PoSpendTypeCategory.objects.bulk_create([PoSpendTypeCategory(category=c) for c in missing])
    return list(
        PoSpendTypeCategory.objects.select_related('category', 'spend_type').order_by('category__name')
    )


def prefix_rows():
    """ตัวอักษรต้นรหัสของสินค้าที่ไม่มีกลุ่มสินค้า (สร้างแถวให้ตัวที่เพิ่งพบ) พร้อมจำนวนสินค้าและตัวอย่าง"""
    found = {}
    for product in Product.objects.filter(category__isnull=True).annotate(
        head=Upper(Left('id', PREFIX_LENGTH))
    ).values('head', 'name').order_by('id'):
        info = found.setdefault(product['head'], {'count': 0, 'example': product['name']})
        info['count'] += 1
    existing = set(PoSpendTypePrefix.objects.values_list('prefix', flat=True))
    PoSpendTypePrefix.objects.bulk_create([PoSpendTypePrefix(prefix=p) for p in found if p and p not in existing])
    rows = list(PoSpendTypePrefix.objects.select_related('spend_type').order_by('prefix'))
    for row in rows:
        info = found.get(row.prefix, {'count': 0, 'example': ''})
        row.product_count, row.example = info['count'], info['example']
    return rows


def _save_choices(queryset, field_prefix, post, type_ids):
    changed = 0
    for row in queryset.select_for_update():
        key = '{}_{}'.format(field_prefix, row.id)
        if key not in post:
            continue
        value = post.get(key) or ''
        new_id = int(value) if value.isdigit() and int(value) in type_ids else None
        if row.spend_type_id != new_id:
            row.spend_type_id = new_id
            row.save(update_fields=['spend_type'])
            changed += 1
    return changed


@transaction.atomic
def save_mapping(post):
    """รับค่าจากฟอร์ม type_<id ของแถวกลุ่มสินค้า> และ prefix_<id ของแถวรหัสสินค้า> = id ของประเภท
    ('' = ยังไม่จับคู่) คืนจำนวนแถวที่เปลี่ยน"""
    type_ids = set(PoSpendType.objects.values_list('id', flat=True))
    return _save_choices(PoSpendTypeCategory.objects, 'type', post, type_ids) + _save_choices(
        PoSpendTypePrefix.objects, 'prefix', post, type_ids
    )


# ------------------------------------------------------- ราคาน้ำมันรายเดือน


class PriceFormError(ValueError):
    pass


def parse_month(value):
    """'2026-11' (input type=month) -> date(2026, 11, 1)"""
    try:
        return datetime.datetime.strptime(value or '', '%Y-%m').date()
    except ValueError as exc:
        raise PriceFormError('เดือนไม่ถูกต้อง') from exc


def parse_price(value):
    try:
        price = Decimal((value or '').replace(',', '').strip()).quantize(Decimal('0.01'))
    except InvalidOperation as exc:
        raise PriceFormError('ราคาต้องเป็นตัวเลข') from exc
    if not Decimal('0') < price < Decimal('1000'):
        raise PriceFormError('ราคาต้องมากกว่า 0 และน้อยกว่า 1,000 บาท/ลิตร')
    return price


def save_manual_price(month_value, price_value):
    """กรอกราคาเฉลี่ยของเดือนเอง ติ๊ก "กรอกเอง" ให้ ระบบจะไม่คำนวณทับ"""
    month = parse_month(month_value)
    price = parse_price(price_value)
    obj, _ = MarketOilPriceMonthly.objects.update_or_create(
        month=month, defaults={'price': price, 'is_manual': True}
    )
    return obj


def reset_to_daily(month_value):
    """เลิกใช้ราคาที่กรอกเอง กลับไปใช้ค่าเฉลี่ยจากราคารายวัน (ไม่มีราคารายวันเลย = ลบเดือนนั้น)"""
    month = parse_month(month_value)
    MarketOilPriceMonthly.objects.filter(month=month).update(is_manual=False)
    obj = recompute_month(month)
    if obj is None or not MarketOilPriceDaily.objects.filter(date__year=month.year, date__month=month.month).exists():
        MarketOilPriceMonthly.objects.filter(month=month).delete()
        return None
    return obj


def monthly_rows(limit=24):
    rows = list(MarketOilPriceMonthly.objects.order_by('-month')[:limit])
    if not rows:
        return rows
    # ราคารายวันล่าสุดของแต่ละเดือน (เรียงตามวันที่ ตัวหลังทับตัวก่อน)
    latest_daily = dict(
        (d.date.replace(day=1), d)
        for d in MarketOilPriceDaily.objects.filter(date__gte=rows[-1].month).order_by('date')
    )
    for row in rows:
        row.latest_daily = latest_daily.get(row.month)
    return rows


def daily_rows(month):
    """ราคารายวันของเดือนนั้น พร้อมส่วนต่างจากวันก่อนหน้า"""
    rows = list(
        MarketOilPriceDaily.objects.filter(date__year=month.year, date__month=month.month).order_by('date')
    )
    previous = MarketOilPriceDaily.objects.filter(date__lt=month).order_by('-date').first()
    prev_price = previous.price if previous else None
    for row in rows:
        row.change = row.price - prev_price if prev_price is not None else None
        prev_price = row.price
    return rows


def selected_month(value, rows):
    """เดือนที่เลือกดูรายวัน (?month=YYYY-MM) ไม่ระบุ = เดือนล่าสุดในตาราง"""
    try:
        return parse_month(value)
    except PriceFormError:
        return rows[0].month if rows else None


def parse_day(value):
    """'2026-11-27' (input type=date) -> date"""
    try:
        return datetime.datetime.strptime(value or '', '%Y-%m-%d').date()
    except ValueError as exc:
        raise PriceFormError('วันที่ไม่ถูกต้อง') from exc


def save_daily_price(day_value, price_value):
    """แก้ราคาของวันที่ดึงมา หรือเพิ่มวันที่ดึงไม่สำเร็จ ติด "แก้เอง" ระบบดึงอัตโนมัติจะไม่เขียนทับ
    แล้วคำนวณค่าเฉลี่ยของเดือนใหม่ (ถ้าเดือนนั้นไม่ได้กรอกราคาเฉลี่ยเอง)"""
    day = parse_day(day_value)
    price = parse_price(price_value)
    obj, _ = MarketOilPriceDaily.objects.update_or_create(
        date=day, defaults={'price': price, 'product_name': product_name(), 'is_manual': True}
    )
    recompute_month(day)
    return obj


def delete_daily_price(day_value):
    """ลบราคาของวันที่ผิด แล้วคำนวณค่าเฉลี่ยของเดือนใหม่ ไม่เหลือวันไหนเลย = ลบค่าเฉลี่ยที่มาจากรายวันด้วย"""
    day = parse_day(day_value)
    deleted, _ = MarketOilPriceDaily.objects.filter(date=day).delete()
    if not deleted:
        raise PriceFormError('ไม่พบราคาของวันที่ {:%d/%m/%Y}'.format(day))
    month = day.replace(day=1)
    if MarketOilPriceDaily.objects.filter(date__year=month.year, date__month=month.month).exists():
        recompute_month(day)
    else:
        MarketOilPriceMonthly.objects.filter(month=month, is_manual=False).delete()
    return day
