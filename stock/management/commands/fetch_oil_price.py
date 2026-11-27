"""ดึงราคาดีเซล B7 ของบางจากวันนี้ เก็บรายวันและคำนวณค่าเฉลี่ยรายเดือน ตั้งให้รันวันละครั้ง (เช่น 06:00 หลังราคามีผล 05:00)

    python manage.py fetch_oil_price
"""

import requests
from django.core.management.base import BaseCommand, CommandError

from stock.oil_price import OilPriceError, fetch_today


class Command(BaseCommand):
    help = 'ดึงราคาน้ำมันตลาด (ดีเซล B7 บางจาก) ของวันนี้'

    def handle(self, *args, **options):
        try:
            day, price = fetch_today()
        except (requests.RequestException, OilPriceError) as exc:
            raise CommandError('ดึงราคาน้ำมันไม่สำเร็จ: {}'.format(exc)) from exc
        self.stdout.write(self.style.SUCCESS('{} ราคา {} บาท/ลิตร'.format(day, price)))
