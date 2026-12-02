from django.db import migrations


def backfill_special_and_po_approver(ComparisonPrice, PurchaseOrder, User, PositionBasePermission):
    """เติมย้อนหลัง (รับ model class เข้ามา ใช้กับ historical model ของ migration)
    โค้ดอยู่ในไฟล์นี้เอง ไม่ import โค้ด runtime (stock.po_follow_cp) เพื่อให้ migrate บน DB ว่างได้เสมอแม้โค้ดจะเปลี่ยนไป
    1) ใบเปรียบเทียบยอดเกินที่รออนุมัติคนที่ 2 แต่ยังไม่มีชื่อ -> ใส่ผู้อนุมัติพิเศษ (CASCP) ถ้ามีคนเดียว
    2) ใบสั่งซื้อจากใบเปรียบเทียบที่รออนุมัติและยังไม่มีผู้อนุมัติ -> ใช้ผู้อนุมัติของใบเปรียบเทียบ
       (ข้ามใบเปรียบเทียบที่ยกเลิก หรือมีขั้นใดไม่อนุมัติ)
    คืน (จำนวนใบเปรียบเทียบที่เติม, จำนวนใบสั่งซื้อที่เติม)"""
    cp_count = 0
    cps = ComparisonPrice.objects.filter(
        is_special_approve_cm=True, special_approver_user__isnull=True,
        special_approver_status_id=1, is_cancel=False,
    )
    for cp in cps:
        if not cp.branch_company_id:
            continue
        position_ids = PositionBasePermission.objects.filter(
            base_permission__codename='CASCP', branch_company=cp.branch_company_id,
        ).values('position_id')
        users = list(User.objects.filter(
            userprofile__position_id__in=position_ids,
            userprofile__branch_company=cp.branch_company_id,
            is_active=True,
        ).distinct()[:2])
        if len(users) != 1:
            continue
        #ใช้ update() ไม่ผ่าน save() ไม่ให้ signal/audit และ auto_now ทำงานตอนเติมย้อนหลัง
        ComparisonPrice.objects.filter(pk=cp.pk).update(special_approver_user=users[0])
        cp_count += 1

    po_count = 0
    pos = PurchaseOrder.objects.filter(
        cp__isnull=False, approver_status_id=1, is_cancel=False, approver_user__isnull=True,
    ).select_related('cp')
    for po in pos:
        cp = po.cp
        #ใบเปรียบเทียบที่ยกเลิก หรือไม่อนุมัติขั้นใดขั้นหนึ่ง ไม่ใส่ผู้อนุมัติให้ใบสั่งซื้อ
        if cp.is_cancel or cp.examiner_status_id == 3 or cp.approver_status_id == 3:
            continue
        if cp.is_special_approve_cm and cp.special_approver_status_id == 3:
            continue
        approver_id = cp.special_approver_user_id if cp.is_special_approve_cm else cp.approver_user_id
        if not approver_id:
            continue
        PurchaseOrder.objects.filter(pk=po.pk).update(approver_user_id=approver_id)
        po_count += 1

    return cp_count, po_count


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
