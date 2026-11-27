"""จับคู่รหัสสินค้าที่ไม่มีกลุ่มสินค้าตามหน้าต้นแบบ Mine PO Spend Dashboard (Build notes for IT)
OF, SF, GE → สำนักงาน · HA, TR, EL → อะไหล่ · PT → เครื่องจักร
SV, SH, BA ไม่ได้ระบุในหน้าต้นแบบ แต่ตัวเลขของหน้าต้นแบบตรงเมื่อจับคู่ตามนี้ (ข้อมูล 3 ม.ค. - 29 ต.ค. 2026)"""

from django.db import migrations

PREFIXES = {
    'OF': 'office', 'SF': 'office', 'GE': 'office',
    'HA': 'parts', 'TR': 'parts', 'EL': 'parts', 'SH': 'parts', 'BA': 'parts',
    'PT': 'capex',
    'SV': 'serv',
}


def seed(apps, schema_editor):
    PoSpendType = apps.get_model('stock', 'PoSpendType')
    PoSpendTypePrefix = apps.get_model('stock', 'PoSpendTypePrefix')
    types = {t.code: t for t in PoSpendType.objects.all()}
    for prefix, code in PREFIXES.items():
        PoSpendTypePrefix.objects.get_or_create(prefix=prefix, defaults={'spend_type': types.get(code)})


class Migration(migrations.Migration):

    dependencies = [
        ('stock', '0164_po_spend_type_prefix'),
    ]

    operations = [
        migrations.RunPython(seed, migrations.RunPython.noop),
    ]
