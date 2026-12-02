"""จับคู่กลุ่มสินค้า → ประเภทค่าใช้จ่ายตั้งต้น และสร้างกลุ่ม POSpend

ชุดเดียวกับที่ตรวจแล้วว่าตัวเลขตรงกับหน้าต้นแบบ Mine PO Spend Dashboard (ข้อมูล 3 ม.ค. - 29 ต.ค. 2026)
จับคู่ตามคำในชื่อกลุ่มสินค้า กลุ่มที่ไม่เข้าคำไหนเป็น "อะไหล่และซ่อมบำรุง"
ใส่เฉพาะแถวที่ยังไม่ได้เลือกประเภท (แถวที่มีคนเลือกไว้แล้วไม่ทับ) แก้ภายหลังได้ที่ Dashboard PO → จับคู่กลุ่มสินค้า
"""

from django.db import migrations

# ประเภท: คำที่อยู่ในชื่อกลุ่มสินค้า (ตรวจตามลำดับ ตัวแรกที่เข้าคือคำตอบ)
RULES = [
    ('fuel', ['น้ำมันดีเซล']),
    ('capex', ['ทรัพย์สิน', 'ยานพาหนะ']),
    ('expl', ['วัตถุระเบิด']),
    ('const', ['วัสดุก่อสร้าง']),
    ('office', ['สำนักงาน', 'เบ็ตเตล็ด', 'เซฟตี้', 'เครื่องชั่ง', 'สวนปาล์ม', 'เครื่องมือช่าง']),
    ('serv', ['ค่าบริการ']),
]
DEFAULT = 'parts'
PO_SPEND_GROUP = 'POSpend'


def spend_code_for(name):
    return next((code for code, words in RULES if any(w in name for w in words)), DEFAULT)


def seed(apps, schema_editor):
    Category = apps.get_model('stock', 'Category')
    PoSpendType = apps.get_model('stock', 'PoSpendType')
    PoSpendTypeCategory = apps.get_model('stock', 'PoSpendTypeCategory')
    Group = apps.get_model('auth', 'Group')

    types = {t.code: t for t in PoSpendType.objects.all()}
    for category in Category.objects.all():
        row, _ = PoSpendTypeCategory.objects.get_or_create(category=category)
        if row.spend_type_id is None:
            row.spend_type = types.get(spend_code_for(category.name))
            row.save(update_fields=['spend_type'])

    Group.objects.get_or_create(name=PO_SPEND_GROUP)


class Migration(migrations.Migration):

    # เปลี่ยนชื่อจาก 0166_seed_po_spend_category_map ตอนเรียงเลข migration ให้ตรงลำดับจริง
    replaces = [('stock', '0166_seed_po_spend_category_map')]

    dependencies = [
        ('stock', '0167_seed_po_spend_type_prefix'),
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.RunPython(seed, migrations.RunPython.noop),
    ]
