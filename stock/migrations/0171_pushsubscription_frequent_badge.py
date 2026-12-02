from django.db import migrations, models


class Migration(migrations.Migration):

    # เปลี่ยนชื่อจาก 0169_pushsubscription_frequent_badge ตอนเรียงเลข migration ให้ตรงลำดับจริง
    replaces = [('stock', '0169_pushsubscription_frequent_badge')]

    dependencies = [
        ('stock', '0170_pushsubscription_last_banner_at'),
    ]

    operations = [
        migrations.AddField(
            model_name='pushsubscription',
            name='frequent_badge',
            field=models.BooleanField(default=False, verbose_name='อัปเดต badge ทุกครั้งที่ตัวเลขเปลี่ยน'),
        ),
    ]
