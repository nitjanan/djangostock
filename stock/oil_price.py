"""ราคาน้ำมันตลาด (ดีเซล B7 บางจาก กทม.) ให้ Mine PO Spend Dashboard เทียบกับราคาที่จ่ายจริงใน PO

API ของบางจากให้เฉพาะราคาเมื่อวาน/วันนี้/พรุ่งนี้ ไม่มีย้อนหลัง จึงดึงวันละครั้งเก็บใน MarketOilPriceDaily
แล้วคำนวณค่าเฉลี่ยรายเดือนลง MarketOilPriceMonthly เดือนที่ติ๊ก is_manual (กรอกเองใน admin) จะไม่ถูกคำนวณทับ
ราคาของ API เป็นราคา กทม. ที่ยังไม่รวมภาษีบำรุงท้องถิ่น
"""

import json
from decimal import ROUND_HALF_UP, Decimal

import requests
from django.conf import settings
from django.db.models import Avg, Count
from django.utils import timezone

from stock.models import MarketOilPriceDaily, MarketOilPriceMonthly

DEFAULT_URL = 'https://oil-price.bangchak.co.th/ApiOilPrice2/th'
DEFAULT_PRODUCT = 'ไฮดีเซล S'  # Hi Diesel S ของบางจาก = ดีเซล B7


class OilPriceError(Exception):
    pass


def price_url():
    return getattr(settings, 'MARKET_OIL_PRICE_URL', DEFAULT_URL)


def product_name():
    return getattr(settings, 'MARKET_OIL_PRODUCT_NAME', DEFAULT_PRODUCT)


def parse_today_price(payload, name):
    """หา PriceToday ของน้ำมันชื่อ name จาก response ของ ApiOilPrice2 (OilList เป็น JSON string ซ้อนอยู่)"""
    try:
        oil_list = json.loads(payload[0]['OilList'])
    except (IndexError, KeyError, TypeError, ValueError) as exc:
        raise OilPriceError('รูปแบบข้อมูลจาก API ราคาน้ำมันเปลี่ยนไป') from exc
    for oil in oil_list:
        if (oil.get('OilName') or '').strip() == name:
            return Decimal(str(oil['PriceToday'])).quantize(Decimal('0.01'))
    raise OilPriceError('ไม่พบน้ำมันชื่อ "{}" ใน API ราคาน้ำมัน'.format(name))


def fetch_today(session=requests):
    response = session.get(price_url(), timeout=20)
    response.raise_for_status()
    name = product_name()
    price = parse_today_price(response.json(), name)
    today = timezone.now().date()  # USE_TZ = False: now() เป็นเวลาท้องถิ่น
    existing = MarketOilPriceDaily.objects.filter(date=today).first()
    if existing and existing.is_manual:
        # วันที่แก้เองในหน้าราคาน้ำมัน ไม่เขียนทับ
        return today, existing.price
    MarketOilPriceDaily.objects.update_or_create(
        date=today, defaults={'product_name': name, 'price': price}
    )
    recompute_month(today)
    return today, price


def recompute_month(day):
    """ค่าเฉลี่ยของวันที่ดึงได้ในเดือนนั้น ข้ามเดือนที่กรอกเอง"""
    month = day.replace(day=1)
    existing = MarketOilPriceMonthly.objects.filter(month=month).first()
    if existing and existing.is_manual:
        return existing
    stats = MarketOilPriceDaily.objects.filter(
        date__year=month.year, date__month=month.month
    ).aggregate(avg=Avg('price'), days=Count('id'))
    if not stats['days']:
        return existing
    avg = Decimal(stats['avg']).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    obj, _ = MarketOilPriceMonthly.objects.update_or_create(
        month=month, defaults={'price': avg, 'days': stats['days'], 'is_manual': False}
    )
    return obj


def monthly_prices(start, end):
    """ราคาเฉลี่ยรายเดือนในช่วงวันที่ ให้ API สรุป PO"""
    rows = MarketOilPriceMonthly.objects.filter(
        month__gte=start.replace(day=1), month__lte=end
    ).order_by('month')
    return [
        {
            'month': r.month.strftime('%Y-%m'),
            'price': float(r.price),
            'days': r.days,
            'manual': r.is_manual,
        }
        for r in rows
    ]
