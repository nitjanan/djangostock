"""ใบสั่งซื้อฉบับแก้ไขที่ตามใบเปรียบเทียบราคา (CP)
โมดูลนี้ import ได้เฉพาะ stock.models / django เท่านั้น (views.py import จากไฟล์นี้ ห้าม import กลับ)"""
from django.contrib.auth.models import User

from stock.models import PositionBasePermission


def cp_special_approver_users(cp):
    """ผู้ที่อนุมัติคนที่ 2 (CASCP) ของใบเปรียบเทียบนี้ได้ เงื่อนไขเดียวกับตอนอนุมัติ:
    ตำแหน่งมีสิทธิ CASCP ของบริษัทของใบ และผู้ใช้อยู่ในบริษัทนั้น"""
    if not cp.branch_company_id:
        return User.objects.none()
    position_ids = PositionBasePermission.objects.filter(
        base_permission__codename = 'CASCP', branch_company = cp.branch_company_id,
    ).values('position_id')
    return User.objects.filter(
        userprofile__position_id__in = position_ids, userprofile__branch_company = cp.branch_company_id, is_active = True,
    ).distinct().order_by('first_name')


def sole_special_approver(cp):
    """ถ้าบริษัทของใบมีผู้อนุมัติพิเศษ (CASCP) คนเดียว คืน user คนนั้น ไม่งั้นคืน None"""
    users = list(cp_special_approver_users(cp)[:2])
    return users[0] if len(users) == 1 else None


def backfill_special_and_po_approver(ComparisonPrice, PurchaseOrder, User, PositionBasePermission):
    """เติมย้อนหลัง (ใช้ใน migration จึงรับ model class เข้ามา ใช้ได้ทั้ง model จริงและ historical model)
    1) ใบเปรียบเทียบยอดเกินที่รออนุมัติคนที่ 2 แต่ยังไม่มีชื่อ -> ใส่ผู้อนุมัติพิเศษถ้ามีคนเดียว
    2) ใบสั่งซื้อจากใบเปรียบเทียบที่รออนุมัติและยังไม่มีผู้อนุมัติ -> ใช้ผู้อนุมัติของใบเปรียบเทียบ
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
        cp.special_approver_user = users[0]
        cp_count += 1

    po_count = 0
    pos = PurchaseOrder.objects.filter(
        cp__isnull=False, approver_status_id=1, is_cancel=False, approver_user__isnull=True,
    ).select_related('cp')
    for po in pos:
        cp = po.cp
        approver_id = cp.special_approver_user_id if cp.is_special_approve_cm else cp.approver_user_id
        if not approver_id:
            continue
        PurchaseOrder.objects.filter(pk=po.pk).update(approver_user_id=approver_id)
        po_count += 1

    return cp_count, po_count
