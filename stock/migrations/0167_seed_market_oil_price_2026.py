"""ราคาดีเซล B7 (ไฮดีเซล S) บางจาก กทม. ย้อนหลังปี 2026 ก่อนเริ่มดึงอัตโนมัติ

ที่มา: https://www.bangchak.co.th/th/oilprice/historical (ปี 2569) วันที่ราคาเปลี่ยน ถึง 26/11/2026
ขยายเป็นราคารายวัน (ราคาเดิมใช้ต่อจนถึงวันที่ราคาเปลี่ยน) ค่าเฉลี่ยรายเดือนจึงถ่วงตามจำนวนวัน
ตรงกับค่าในหน้าต้นแบบ Mine PO Spend Dashboard (ม.ค.-ก.ย. ตรงทุกเดือน)
1-8 ม.ค. ใช้ 29.94 (ราคาก่อนเปลี่ยนวันที่ 9 ม.ค. ตรงกับค่าเฉลี่ย ม.ค. ในหน้าต้นแบบ)

ไม่ทับวันที่มีราคาอยู่แล้ว (ดึงจากบางจาก/กรอกเอง) และไม่คำนวณทับเดือนที่กรอกราคาเฉลี่ยเอง
"""

import datetime
from decimal import ROUND_HALF_UP, Decimal

from django.db import migrations

PRODUCT = 'ไฮดีเซล S'
START = datetime.date(2026, 1, 1)
END = datetime.date(2026, 11, 26)

# วันที่ราคาเปลี่ยน: ราคา (บาท/ลิตร)
CHANGES = {
    '2026-01-01': '29.94', '2026-01-09': '29.94', '2026-02-18': '29.94', '2026-03-10': '29.94',
    '2026-03-18': '30.44', '2026-03-21': '31.14', '2026-03-24': '32.94', '2026-03-26': '38.94',
    '2026-03-31': '40.74', '2026-04-02': '44.24', '2026-04-03': '47.74', '2026-04-04': '47.74',
    '2026-04-05': '50.54', '2026-04-09': '48.40', '2026-04-11': '44.40', '2026-04-17': '42.90',
    '2026-04-21': '41.70', '2026-04-24': '40.20', '2026-05-01': '40.80', '2026-05-08': '39.95',
    '2026-05-13': '40.75', '2026-05-14': '41.45', '2026-05-19': '42.20', '2026-05-20': '42.20',
    '2026-05-26': '41.20', '2026-05-29': '41.20', '2026-05-30': '40.70', '2026-06-04': '41.50',
    '2026-06-06': '40.80', '2026-06-09': '41.30', '2026-06-11': '40.80', '2026-06-13': '39.80',
    '2026-06-16': '38.80', '2026-06-17': '38.80', '2026-06-19': '37.50', '2026-06-25': '37.50',
    '2026-07-01': '37.50', '2026-07-03': '37.50', '2026-07-08': '34.94', '2026-07-22': '35.79',
    '2026-07-23': '36.69', '2026-08-06': '36.69', '2026-08-12': '37.54', '2026-08-19': '38.39',
    '2026-09-02': '39.14', '2026-09-09': '39.84', '2026-09-15': '40.69', '2026-09-24': '41.44',
    '2026-10-02': '42.19', '2026-10-09': '42.94', '2026-10-21': '43.54', '2026-10-28': '43.54',
    '2026-10-29': '42.54', '2026-11-05': '42.54', '2026-11-06': '41.79', '2026-11-11': '40.79',
    '2026-11-18': '39.99', '2026-11-19': '39.99', '2026-11-20': '39.94', '2026-11-25': '39.34',
    '2026-11-26': '39.34',
}


def daily_prices():
    changes = {datetime.date.fromisoformat(d): Decimal(p) for d, p in CHANGES.items()}
    price = None
    day = START
    while day <= END:
        price = changes.get(day, price)
        yield day, price
        day += datetime.timedelta(days=1)


def seed(apps, schema_editor):
    Daily = apps.get_model('stock', 'MarketOilPriceDaily')
    Monthly = apps.get_model('stock', 'MarketOilPriceMonthly')

    existing = set(Daily.objects.filter(date__range=(START, END)).values_list('date', flat=True))
    Daily.objects.bulk_create([
        Daily(date=day, product_name=PRODUCT, price=price, is_manual=False)
        for day, price in daily_prices() if day not in existing
    ])

    for month in range(START.month, END.month + 1):
        first = datetime.date(START.year, month, 1)
        row = Monthly.objects.filter(month=first).first()
        if row and row.is_manual:
            continue
        prices = list(Daily.objects.filter(date__year=first.year, date__month=month).values_list('price', flat=True))
        if not prices:
            continue
        avg = (sum(prices) / len(prices)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        Monthly.objects.update_or_create(month=first, defaults={'price': avg, 'days': len(prices), 'is_manual': False})


class Migration(migrations.Migration):

    dependencies = [
        ('stock', '0166_seed_po_spend_category_map'),
    ]

    operations = [
        migrations.RunPython(seed, migrations.RunPython.noop),
    ]
