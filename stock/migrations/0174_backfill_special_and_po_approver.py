from django.db import migrations

from stock.po_follow_cp import backfill_special_and_po_approver


def forward(apps, schema_editor):
    backfill_special_and_po_approver(
        apps.get_model('stock', 'ComparisonPrice'),
        apps.get_model('stock', 'PurchaseOrder'),
        apps.get_model('auth', 'User'),
        apps.get_model('stock', 'PositionBasePermission'),
    )


class Migration(migrations.Migration):

    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),
        ('stock', '0173_purchaseorder_is_wait_cp'),
    ]

    operations = [
        migrations.RunPython(forward, migrations.RunPython.noop),
    ]
