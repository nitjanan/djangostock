"""ประเภทค่าใช้จ่ายตั้งต้น 7 ประเภทตาม Mine PO Spend Dashboard และแถวจับคู่ (ยังไม่เลือกประเภท)
ให้ทุกกลุ่มสินค้าที่มีอยู่ เพื่อให้จับคู่ได้ในหน้า admin หน้าเดียว"""

from django.db import migrations

SPEND_TYPES = [
    # code, ชื่อ, เป็นน้ำมัน
    ('fuel', 'น้ำมันเชื้อเพลิง', True),
    ('parts', 'อะไหล่และซ่อมบำรุง', False),
    ('capex', 'เครื่องจักรและยานพาหนะ', False),
    ('expl', 'วัตถุระเบิดและการเจาะ', False),
    ('const', 'วัสดุก่อสร้างและหิน', False),
    ('office', 'สำนักงาน ความปลอดภัย และทั่วไป', False),
    ('serv', 'ค่าบริการ', False),
]


def seed(apps, schema_editor):
    PoSpendType = apps.get_model('stock', 'PoSpendType')
    PoSpendTypeCategory = apps.get_model('stock', 'PoSpendTypeCategory')
    Category = apps.get_model('stock', 'Category')
    for order, (code, name, is_oil) in enumerate(SPEND_TYPES, start=1):
        PoSpendType.objects.get_or_create(
            code=code, defaults={'name': name, 'is_oil': is_oil, 'sort_order': order}
        )
    for category in Category.objects.all():
        PoSpendTypeCategory.objects.get_or_create(category=category)


class Migration(migrations.Migration):

    # เปลี่ยนชื่อจาก 0162_seed_po_spend_types ตอนเรียงเลข migration ให้ตรงลำดับจริง
    replaces = [('stock', '0162_seed_po_spend_types')]

    dependencies = [
        ('stock', '0163_po_spend_and_market_oil_price'),
    ]

    operations = [
        migrations.RunPython(seed, migrations.RunPython.noop),
    ]
