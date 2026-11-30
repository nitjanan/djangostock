"""ราคาน้ำมันตลาด (ดีเซล B7 บางจาก กทม.) ให้ Mine PO Spend Dashboard เทียบกับราคาที่จ่ายจริงใน PO

API ของบางจากให้เฉพาะราคาเมื่อวาน/วันนี้/พรุ่งนี้ ไม่มีย้อนหลัง จึงดึงวันละครั้งเก็บใน MarketOilPriceDaily
แล้วคำนวณค่าเฉลี่ยรายเดือนลง MarketOilPriceMonthly เดือนที่ติ๊ก is_manual (กรอกเองใน admin) จะไม่ถูกคำนวณทับ
ยกเว้นตอนแก้ราคารายวันในหน้าราคาน้ำมัน (force) ซึ่งถือว่าราคาเดือน = ค่าเฉลี่ยของราคารายวันเสมอ

ดึงอัตโนมัติ 2 ทาง: งานตั้งเวลา (manage.py fetch_oil_price) และ ensure_today_price()
ที่ดึงเองครั้งแรกที่ต้องใช้ในวันนั้น (ตอน dashboard sync เรียก API สรุป PO / เปิดหน้าราคาน้ำมัน) ไว้กันงานตั้งเวลาพลาด
ราคาของ API เป็นราคา กทม. ที่ยังไม่รวมภาษีบำรุงท้องถิ่น
"""

import json
from decimal import ROUND_HALF_UP, Decimal

import logging

import requests
from django.conf import settings
from django.core.cache import cache
from django.db.models import Avg, Count
from django.utils import timezone

from stock.models import MarketOilPriceDaily, MarketOilPriceMonthly

DEFAULT_URL = 'https://oil-price.bangchak.co.th/ApiOilPrice2/th'
DEFAULT_PRODUCT = 'ไฮดีเซล S'  # Hi Diesel S ของบางจาก = ดีเซล B7
PRICE_EFFECTIVE_HOUR = 5  # บางจากประกาศราคาวันใหม่มีผล 05:00 ก่อนหน้านั้น "ราคาวันนี้" ยังเป็นของเมื่อวาน
AUTO_FETCH_TIMEOUT = 5  # ดึงเองระหว่างที่มีคนรอ (API/หน้าเว็บ) ไม่ให้รอนาน
AUTO_FETCH_RETRY_SECONDS = 60 * 60  # ดึงไม่สำเร็จ รออย่างน้อย 1 ชม. ก่อนลองใหม่

logger = logging.getLogger(__name__)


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


def fetch_today(session=requests, timeout=20):
    response = session.get(price_url(), timeout=timeout)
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


def recompute_month(day, force=False):
    """ค่าเฉลี่ยของราคารายวันในเดือนนั้น ข้ามเดือนที่กรอกเอง (force = คำนวณทับด้วย
    และถ้าไม่เหลือราคารายวันเลยก็ลบราคาเดือนนั้นออก)"""
    month = day.replace(day=1)
    existing = MarketOilPriceMonthly.objects.filter(month=month).first()
    if existing and existing.is_manual and not force:
        return existing
    stats = MarketOilPriceDaily.objects.filter(
        date__year=month.year, date__month=month.month
    ).aggregate(avg=Avg('price'), days=Count('id'))
    if not stats['days']:
        if force and existing:
            existing.delete()
            return None
        return existing
    avg = Decimal(stats['avg']).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    obj, _ = MarketOilPriceMonthly.objects.update_or_create(
        month=month, defaults={'price': avg, 'days': stats['days'], 'is_manual': False}
    )
    return obj


def ensure_today_price(now=None):
    """ดึงราคาของวันนี้ถ้ายังไม่มี (สำรองงานตั้งเวลา) เรียกได้บ่อยโดยไม่ยิงบางจากซ้ำ:
    มีราคาวันนี้แล้ว / ก่อน 05:00 / เพิ่งลองไม่ถึง 1 ชม. = ไม่ทำอะไร  ดึงไม่สำเร็จไม่ทำให้งานที่เรียกพัง"""
    if not getattr(settings, 'MARKET_OIL_AUTO_FETCH', True):
        return None
    now = now or timezone.now()
    today = now.date()
    if now.hour < PRICE_EFFECTIVE_HOUR or MarketOilPriceDaily.objects.filter(date=today).exists():
        return None
    if not cache.add('oil-price-auto-fetch:{}'.format(today), True, AUTO_FETCH_RETRY_SECONDS):
        return None
    try:
        return fetch_today(timeout=AUTO_FETCH_TIMEOUT)
    except (requests.RequestException, OilPriceError):
        logger.warning('auto fetch oil price failed', exc_info=True)
        return None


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
