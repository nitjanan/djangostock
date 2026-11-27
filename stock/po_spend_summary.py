"""สรุปยอด PO ให้ Mine PO Spend Dashboard (ข้อมูลชุดเดียวกับปุ่ม PO to Express แต่สรุปก่อนส่ง)

PO ที่นับ: อนุมัติแล้ว (approver_status = 2) ไม่ถูกยกเลิก เดือน = เดือนของวันที่ PO (created)

- ยอดของแต่ละบรรทัด = ราคารวมของบรรทัด × ยอดรวมทั้งสิ้นของ PO ÷ ผลรวมราคารวมทุกบรรทัดใน PO
  กระจาย VAT และส่วนลดท้ายบิลลงทุกบรรทัด ผลรวมของบรรทัดจึงเท่ากับยอด PO (รวม VAT) พอดี
- บริษัท: ไม่นับบริษัทที่ไม่ใช่เหมือง (EXCLUDED_COMPANIES เช่น J1 เจ.โอ.บี) ตามหน้าต้นแบบ
  เปลี่ยนได้ที่ settings.PO_SPEND_EXCLUDED_COMPANIES
- ประเภทค่าใช้จ่าย: กลุ่มสินค้า → PoSpendType ตามตาราง PoSpendTypeCategory
  สินค้าที่ไม่มีกลุ่มสินค้าใช้ 2 ตัวอักษรแรกของรหัสสินค้าตาม PoSpendTypePrefix (เช่น PT → เครื่องจักร)
  ที่ยังจับคู่ไม่ได้รวมไว้ที่ประเภท "unmapped"
- PO น้ำมัน: PO ที่มีอย่างน้อย 1 บรรทัดเป็นประเภทที่ is_oil
- ลิตร: ผลรวม quantity ของบรรทัดประเภทน้ำมัน
- ช่วงมูลค่า: จัด PO ลงช่วงตามยอดรวมทั้งสิ้น (รวมขอบบน) 0–10,000, 10,000.01–20,000, … , 90,000.01–100,000, เกิน 100,000
- จำนวนเครื่องจักร: จำนวนรหัสรถ/เครื่องจักร (Requisition.car) ที่ไม่ซ้ำกันในบรรทัด PO ของเดือนนั้น
  ไม่นับรหัสแผนก (ขึ้นต้นด้วย A เช่น A18 พัสดุ, A22 ธุรการ) และ OTHER
"""

import math
from collections import defaultdict
from datetime import datetime
from decimal import Decimal

from django.conf import settings

from stock.models import BaseBranchCompany, PoSpendType, PoSpendTypeCategory, PoSpendTypePrefix, PurchaseOrderItem
from stock.oil_price import monthly_prices

APPROVED = 2
UNMAPPED = {'code': 'unmapped', 'name': 'ยังไม่จับคู่', 'is_oil': False}
PREFIX_LENGTH = 2
NON_MACHINE_PREFIXES = ('A',)  # รหัสแผนก/หน่วยงาน
NON_MACHINE_CODES = ('OTHER',)
BAND_LABELS = ['0-10K'] + ['{}-{}K'.format(n * 10, n * 10 + 10) for n in range(1, 10)] + ['>100K']


def band_index(amount):
    """ช่วงมูลค่าของ PO (0-10) ตามยอดรวมทั้งสิ้น ขอบบนนับอยู่ในช่วงนั้น"""
    if amount <= 10000:
        return 0
    return min(10, math.ceil(amount / 10000) - 1)


def excluded_companies():
    return set(getattr(settings, 'PO_SPEND_EXCLUDED_COMPANIES', ('ALL', 'J1')))


def is_machine(code):
    code = (code or '').strip().upper()
    return bool(code) and code not in NON_MACHINE_CODES and not code.startswith(NON_MACHINE_PREFIXES)


def _parse(day):
    return datetime.strptime(day, '%Y-%m-%d').date()


def _r(value, digits=2):
    return round(float(value), digits)


def collect_po_spend_summary(start_date, end_date):
    start, end = _parse(start_date), _parse(end_date)

    types = list(PoSpendType.objects.order_by('sort_order', 'id').values('id', 'code', 'name', 'is_oil'))
    type_by_id = {t['id']: t for t in types}
    category_type = {
        m['category_id']: type_by_id[m['spend_type_id']]
        for m in PoSpendTypeCategory.objects.filter(spend_type__isnull=False).values('category_id', 'spend_type_id')
    }
    prefix_type = {
        m['prefix']: type_by_id[m['spend_type_id']]
        for m in PoSpendTypePrefix.objects.filter(spend_type__isnull=False).values('prefix', 'spend_type_id')
    }

    def spend_type_of(line):
        category = line['item__product__category_id']
        if category is not None:
            return category_type.get(category, UNMAPPED)
        prefix = (line['item__product_id'] or '')[:PREFIX_LENGTH].upper()
        return prefix_type.get(prefix, UNMAPPED)

    lines = list(
        PurchaseOrderItem.objects.filter(
            po__approver_status_id=APPROVED,
            po__is_cancel=False,
            po__created__range=(start, end),
        ).exclude(
            po__branch_company__code__in=excluded_companies(),
        ).values(
            'po_id', 'po__created', 'po__branch_company__code', 'po__amount', 'price', 'quantity',
            'item__product__name', 'item__product_name', 'item__product__category_id',
            'item__product__category__name', 'item__product_id',
            'item__requisit__car_id', 'item__requisit__car__code',
        )
    )

    # ผลรวมราคารวมของบรรทัดในแต่ละ PO ไว้กระจายยอดรวมทั้งสิ้น
    line_total = defaultdict(Decimal)
    for line in lines:
        line_total[line['po_id']] += line['price'] or Decimal('0')

    spend = defaultdict(lambda: {'amount': Decimal('0'), 'lines': 0, 'litres': Decimal('0'), 'largest': None})
    pos = {}  # po_id → (company, month, amount, is_oil)
    machines = defaultdict(set)
    unmapped = defaultdict(lambda: {'amount': Decimal('0'), 'lines': 0})

    for line in lines:
        po_id = line['po_id']
        company = line['po__branch_company__code'] or '-'
        month = line['po__created'].strftime('%Y-%m')
        po_amount = line['po__amount'] if line['po__amount'] is not None else line_total[po_id]
        price = line['price'] or Decimal('0')
        amount = price * po_amount / line_total[po_id] if line_total[po_id] else Decimal('0')

        spend_type = spend_type_of(line)
        if spend_type is UNMAPPED:
            name = line['item__product__category__name'] or '(ไม่มีกลุ่มสินค้า) รหัสขึ้นต้น {}'.format(
                (line['item__product_id'] or '-')[:PREFIX_LENGTH].upper())
            unmapped[name]['amount'] += amount
            unmapped[name]['lines'] += 1

        cell = spend[(spend_type['code'], company, month)]
        cell['amount'] += amount
        cell['lines'] += 1
        if spend_type['is_oil']:
            cell['litres'] += line['quantity'] or Decimal('0')
        if cell['largest'] is None or amount > cell['largest'][1]:
            product = line['item__product__name'] or line['item__product_name'] or ''
            cell['largest'] = (product, amount)

        was_oil = pos[po_id][3] if po_id in pos else False
        pos[po_id] = (company, month, po_amount, was_oil or spend_type['is_oil'])

        if line['item__requisit__car_id'] and is_machine(line['item__requisit__car__code']):
            machines[(company, month)].add(line['item__requisit__car_id'])

    paycategory = []
    for spend_type in types + [UNMAPPED]:
        data = [
            {
                'company': company,
                'month': month,
                'amount': _r(cell['amount']),
                'lines': cell['lines'],
                'litres': _r(cell['litres']),
                'largest': {'product': cell['largest'][0], 'amount': _r(cell['largest'][1])},
            }
            for (code, company, month), cell in sorted(spend.items())
            if code == spend_type['code']
        ]
        if spend_type is UNMAPPED and not data:
            continue
        paycategory.append({
            'code': spend_type['code'],
            'name': spend_type['name'],
            'is_oil': spend_type['is_oil'],
            'data': data,
        })

    po_count = defaultdict(lambda: {'oil': 0, 'non_oil': 0})
    bands = defaultdict(lambda: {'count': 0, 'amount': Decimal('0')})
    for company, month, amount, is_oil in pos.values():
        po_count[(company, month)]['oil' if is_oil else 'non_oil'] += 1
        band = bands[(company, month, is_oil, band_index(amount))]
        band['count'] += 1
        band['amount'] += amount

    companies = dict(BaseBranchCompany.objects.exclude(code='ALL').values_list('code', 'name'))
    used = sorted({company for company, _ in po_count})

    return {
        'start': start_date,
        'end': end_date,
        'companies': [{'code': code, 'name': companies.get(code) or code} for code in used],
        'paycategory': paycategory,
        'po_count': [
            {'company': c, 'month': m, 'oil': v['oil'], 'non_oil': v['non_oil']}
            for (c, m), v in sorted(po_count.items())
        ],
        'amount_band': [
            {'company': c, 'month': m, 'oil': oil, 'band': b, 'label': BAND_LABELS[b],
             'count': v['count'], 'amount': _r(v['amount'])}
            for (c, m, oil, b), v in sorted(bands.items())
        ],
        'machines': [
            {'company': c, 'month': m, 'count': len(cars)}
            for (c, m), cars in sorted(machines.items())
        ],
        'market_price': monthly_prices(start, end),
        'unmapped_categories': [
            {'name': name, 'amount': _r(v['amount']), 'lines': v['lines']}
            for name, v in sorted(unmapped.items(), key=lambda kv: -kv[1]['amount'])
        ],
    }
