"""หน้าตั้งค่าของ Mine PO Spend Dashboard ในระบบ Stock (ไม่ต้องเข้า Django admin)

- จับคู่กลุ่มสินค้า → ประเภทค่าใช้จ่าย
- ราคาน้ำมันตลาด (ดีเซล B7) รายวัน: ดู/เพิ่ม/แก้/ลบ ราคาเดือนคำนวณจากราคารายวันเอง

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


# ------------------------------------------------------- ราคาน้ำมันตลาด
# หน้าเว็บจัดการแค่ราคารายวัน ราคาเดือน = ค่าเฉลี่ยของราคารายวันในเดือนนั้นเสมอ (คำนวณให้เอง)


class PriceFormError(ValueError):
    pass


def parse_price(value):
    try:
        price = Decimal((value or '').replace(',', '').strip()).quantize(Decimal('0.01'))
    except InvalidOperation as exc:
        raise PriceFormError('ราคาต้องเป็นตัวเลข') from exc
    if not Decimal('0') < price < Decimal('1000'):
        raise PriceFormError('ราคาต้องมากกว่า 0 และน้อยกว่า 1,000 บาท/ลิตร')
    return price


def parse_day(value):
    """'2026-11-27' (input type=date) -> date"""
    try:
        return datetime.datetime.strptime(value or '', '%Y-%m-%d').date()
    except ValueError as exc:
        raise PriceFormError('วันที่ไม่ถูกต้อง') from exc


def price_years(today):
    """ปีที่มีราคาน้ำมันตลาด (ใหม่สุดก่อน) อย่างน้อยมีปีปัจจุบัน"""
    years = {today.year}
    years.update(d.year for d in MarketOilPriceDaily.objects.dates('date', 'year'))
    return sorted((y for y in years if y <= today.year), reverse=True)


def daily_list(year, month=None):
    """ราคารายวันของปี (หรือเฉพาะเดือนนั้น) ใหม่สุดก่อน พร้อมส่วนต่างจากวันก่อนหน้า"""
    days = MarketOilPriceDaily.objects.filter(date__year=year)
    start = datetime.date(year, 1, 1)
    if month:
        days = days.filter(date__month=month)
        start = datetime.date(year, month, 1)
    rows = list(days.order_by('date'))
    previous = MarketOilPriceDaily.objects.filter(date__lt=start).order_by('-date').first()
    prev_price = previous.price if previous else None
    for row in rows:
        row.change = row.price - prev_price if prev_price is not None else None
        prev_price = row.price
    return rows[::-1]


TH_MONTHS = ['ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.']


def month_averages(year):
    """ราคาเฉลี่ยรายเดือนของปีที่ Dashboard ใช้ (อ่านอย่างเดียว) พร้อมชื่อเดือนไทย เช่น พ.ย. 69"""
    rows = list(MarketOilPriceMonthly.objects.filter(month__year=year).order_by('month'))
    for row in rows:
        row.label = '{} {}'.format(TH_MONTHS[row.month.month - 1], str(row.month.year + 543)[-2:])
    return rows


def save_daily_price(day_value, price_value):
    """เพิ่มหรือแก้ราคาของวันนั้น ติด "แก้เอง" ระบบดึงอัตโนมัติจะไม่เขียนทับ แล้วคำนวณราคาเดือนใหม่"""
    day = parse_day(day_value)
    price = parse_price(price_value)
    obj, _ = MarketOilPriceDaily.objects.update_or_create(
        date=day, defaults={'price': price, 'product_name': product_name(), 'is_manual': True}
    )
    recompute_month(day, force=True)
    return obj


def delete_daily_price(day_value):
    """ลบราคาของวันนั้น แล้วคำนวณราคาเดือนใหม่ (ไม่เหลือวันไหนเลย = เดือนนั้นไม่มีราคา)"""
    day = parse_day(day_value)
    deleted, _ = MarketOilPriceDaily.objects.filter(date=day).delete()
    if not deleted:
        raise PriceFormError('ไม่พบราคาของวันที่ {:%d/%m/%Y}'.format(day))
    recompute_month(day, force=True)
    return day
