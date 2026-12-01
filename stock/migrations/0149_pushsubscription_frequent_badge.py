from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('stock', '0148_pushsubscription_last_banner_at'),
    ]

    operations = [
        migrations.AddField(
            model_name='pushsubscription',
            name='frequent_badge',
            field=models.BooleanField(default=False, verbose_name='อัปเดต badge ทุกครั้งที่ตัวเลขเปลี่ยน'),
        ),
    ]
