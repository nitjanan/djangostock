"""ใบสั่งซื้อฉบับแก้ไขที่ตามใบเปรียบเทียบราคา (CP)
โมดูลนี้ import ได้เฉพาะ stock.models / django เท่านั้น (views.py import จากไฟล์นี้ ห้าม import กลับ)"""
from collections import Counter
from decimal import Decimal, InvalidOperation

from django.contrib.auth.models import User
from django.utils import timezone

from stock.models import (
    ComparisonPriceDistributor, ComparisonPriceItem, PositionBasePermission, PurchaseOrder, PurchaseOrderItem,
    Receive, ReceiveItem,
)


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


def selected_cpd(cp):
    """ผู้จำหน่ายที่เลือกของใบเปรียบเทียบ (ไม่เจอหรือซ้ำ คืน None)"""
    if not cp.select_bidder_id:
        return None
    cpds = list(ComparisonPriceDistributor.objects.filter(cp=cp, distributor=cp.select_bidder_id)[:2])
    return cpds[0] if len(cpds) == 1 else None


def cp_fully_approved(cp):
    """ใบเปรียบเทียบอนุมัติครบ: ตรวจสอบ + อนุมัติ (+ อนุมัติพิเศษถ้ายอดเกิน) ไม่ร่าง ไม่ยกเลิก"""
    if cp.is_draft or cp.is_cancel:
        return False
    if cp.examiner_status_id != 2 or cp.approver_status_id != 2:
        return False
    if cp.is_special_approve_cm and cp.special_approver_status_id != 2:
        return False
    return True


def cp_final_approver(cp):
    """ผู้อนุมัติคนสุดท้ายของใบเปรียบเทียบ (ผู้อนุมัติพิเศษถ้ายอดเกิน ไม่งั้นผู้อนุมัติ)"""
    return cp.special_approver_user if cp.is_special_approve_cm else cp.approver_user


def _num(value):
    return Decimal(value) if value not in (None, '') else Decimal('0')


def _discount_key(value):
    """ส่วนลดเป็นข้อความ (ตัวเลข หรือ %) ว่าง/None = 0, ตัวเลขเทียบเป็น Decimal"""
    text = str(value).strip() if value is not None else ''
    if text == '':
        return Decimal('0')
    try:
        return Decimal(text)
    except InvalidOperation:
        return text


def _item_key(obj):
    return (
        obj.item_id, _num(obj.quantity), obj.unit_id, _num(obj.unit_price),
        _discount_key(obj.discount), _num(obj.price),
    )


def po_matches_cp(po, cp):
    """ใบสั่งซื้อตรงกับร้านที่เลือกในใบเปรียบเทียบ: ผู้จำหน่าย ประเภทภาษี ยอดรวม 6 ช่อง และรายการ
    (ไม่สนลำดับและ description)"""
    cpd = selected_cpd(cp)
    if cpd is None:
        return False
    if po.distributor_id != cpd.distributor_id or po.vat_type_id != cpd.vat_type_id:
        return False
    for field in ('total_price', 'total_after_discount', 'freight', 'vat', 'amount'):
        if _num(getattr(po, field)) != _num(getattr(cpd, field)):
            return False
    if _discount_key(po.discount) != _discount_key(cpd.discount):
        return False
    po_items = Counter(_item_key(i) for i in PurchaseOrderItem.objects.filter(po=po))
    cp_items = Counter(_item_key(i) for i in ComparisonPriceItem.objects.filter(cp=cp.id, bidder=cpd))
    #ใบเปรียบเทียบที่ร้านที่เลือกไม่มีรายการ ถือว่าไม่ตรง (ว่างเท่ากับว่างห้ามนับว่าตรง เพราะตรงแล้วอนุมัติอัตโนมัติ)
    if not cp_items:
        return False
    return po_items == cp_items


def cp_blocked(cp):
    """ใบเปรียบเทียบถูกยกเลิก หรือมีขั้นใดไม่อนุมัติ (status 3) ใบสั่งซื้อฉบับแก้ไขจึงส่งอนุมัติไม่ได้"""
    if cp.is_cancel:
        return True
    if cp.examiner_status_id == 3 or cp.approver_status_id == 3:
        return True
    return bool(cp.is_special_approve_cm and cp.special_approver_status_id == 3)


def po_has_receipt(po):
    """ใบสั่งซื้อมีการรับสินค้าแล้ว จึงห้ามดึงข้อมูลทับ (ลบรายการเดิมแล้วสร้างใหม่ ข้อมูลรับของจะหาย)
    - สถานะรับของที่มาจากการอัปโหลด/ซิงก์รับสินค้า (confirmUpload / autoUploadeRecive): po.is_receive, receive_update, รายการ is_receive
    - ใบรับสินค้า/รายการรับสินค้าในระบบ (ลบรายการใบสั่งซื้อจะลบรายการรับสินค้าตาม CASCADE)"""
    if po.is_receive or po.receive_update is not None:
        return True
    if PurchaseOrderItem.objects.filter(po=po, is_receive=True).exists():
        return True
    return Receive.objects.filter(po=po).exists() or ReceiveItem.objects.filter(item__po=po).exists()


def cp_final_approved_at(cp):
    """เวลาที่ผู้อนุมัติคนสุดท้ายของใบเปรียบเทียบอนุมัติ (ผู้อนุมัติพิเศษถ้ายอดเกิน ไม่งั้นผู้อนุมัติ)"""
    return cp.special_approver_update if cp.is_special_approve_cm else cp.approver_update


def cp_approved_during_revision(po, cp):
    """ใบเปรียบเทียบอนุมัติครบหลังการอนุมัติครั้งล่าสุดของใบสั่งซื้อ (re_approve_prev_decision_at จำเฉพาะใบที่เคยอนุมัติ)
    ใบที่ถูกปฏิเสธ หรือไม่รู้เวลานั้น ใช้เวลาที่กดขอเปลี่ยนแปลงรอบนี้แทน และต้องมีผู้อนุมัติ
    - ขอเปลี่ยนแปลงใบเปรียบเทียบและอนุมัติเสร็จก่อน แล้วจึงขอเปลี่ยนแปลงใบสั่งซื้อ -> นับ (อนุมัติหลังการตัดสินใจเดิม)
    - กันใบที่ผู้อนุมัติใบสั่งซื้อปฏิเสธแล้วขอแก้ แต่ใบเปรียบเทียบไม่ได้อนุมัติใหม่ แล้วอนุมัติเองโดยข้ามผู้อนุมัติ"""
    approved_at = cp_final_approved_at(cp)
    if po.re_approve_requested_at is None or approved_at is None or cp_final_approver(cp) is None:
        return False
    baseline = po.re_approve_prev_decision_at or po.re_approve_requested_at
    return approved_at >= baseline


def po_approver_matches_cp(po, cp):
    """ผู้อนุมัติของใบสั่งซื้อเป็นคนเดียวกับผู้อนุมัติคนสุดท้ายของใบเปรียบเทียบ"""
    final = cp_final_approver(cp)
    return final is not None and po.approver_user_id == final.id


def po_can_follow_cp_approval(po, cp):
    """ใบสั่งซื้อฉบับแก้ไขที่ตรงกับใบเปรียบเทียบ (อนุมัติครบแล้ว) อนุมัติตามใบเปรียบเทียบได้โดยไม่ต้องผ่านผู้อนุมัติใบสั่งซื้อ เมื่อ
    - ใบเปรียบเทียบอนุมัติหลังการอนุมัติครั้งล่าสุดของใบสั่งซื้อ/หลังขอเปลี่ยนแปลงรอบนี้ (แก้ทั้งสองใบ), หรือ
    - ขอเปลี่ยนแปลงเฉพาะใบสั่งซื้อ: ใบเคยอนุมัติแล้ว (ไม่ใช่ถูกปฏิเสธ/ยกเลิก) และผู้อนุมัติตรงกับใบเปรียบเทียบ
      (ร้านค้า ราคา รายการ ตรวจด้วย po_matches_cp ที่ผู้เรียก)
    ใบที่ผู้อนุมัติใบสั่งซื้อปฏิเสธ ต้องกลับไปที่ผู้อนุมัติใบสั่งซื้อ เว้นแต่ใบเปรียบเทียบอนุมัติใหม่หลังขอเปลี่ยนแปลงรอบนี้"""
    if cp_approved_during_revision(po, cp):
        return True
    return po.re_approve_prev_decision_at is not None and po_approver_matches_cp(po, cp)


def approve_po_by_cp(po, cp):
    """ตั้งฟิลด์ให้ใบสั่งซื้ออนุมัติแล้วตามใบเปรียบเทียบที่อนุมัติครบ (ไม่ save)"""
    po.approver_status_id = 2
    po.approver_user = cp_final_approver(cp)
    po.approver_update = timezone.now()
    po.is_draft = False
    po.is_wait_cp = False
    po.auto_approved_by_cp = True


def submit_po_follow_cp(po, cp):
    """ส่งอนุมัติใบสั่งซื้อฉบับแก้ไขที่มาจากใบเปรียบเทียบ ตั้งฟิลด์บน po (ไม่ save) แล้วคืนผล
    'approved' | 'sent' | 'wait' | 'blocked_mismatch' | 'blocked_cp'
    po_matches_cp อ่านรายการจากฐานข้อมูล ต้องเรียกหลังบันทึกรายการของ po แล้ว"""
    if cp_blocked(cp):
        return 'blocked_cp'
    #ฉบับแก้ไขเก่าที่ไม่รู้เวลาขอเปลี่ยนแปลง: ไม่รอและไม่อนุมัติเอง ส่งให้ผู้อนุมัติใบสั่งซื้อเสมอ
    #(ผู้อนุมัติกดอนุมัติไม่ได้จนกว่าใบเปรียบเทียบอนุมัติครบ ตรวจใน editPOApprove)
    if po.re_approve_requested_at is None:
        po.auto_approved_by_cp = False
        po.is_draft = False
        po.is_wait_cp = False
        return 'sent'
    matches = po_matches_cp(po, cp)
    if cp_fully_approved(cp):
        po.auto_approved_by_cp = False
        if matches and po_can_follow_cp_approval(po, cp):
            approve_po_by_cp(po, cp)
            return 'approved'
        po.is_draft = False
        po.is_wait_cp = False
        return 'sent'
    po.auto_approved_by_cp = False
    if matches:
        po.is_draft = True
        po.is_wait_cp = True
        return 'wait'
    return 'blocked_mismatch'


def settle_waiting_pos(cp):
    """ใบเปรียบเทียบเปลี่ยนสถานะ: ปล่อยหรือคืนใบสั่งซื้อฉบับแก้ไขที่รออยู่ (is_wait_cp) คืนจำนวนใบที่เปลี่ยน
    - อนุมัติครบ + ตรงกับใบเปรียบเทียบ + อนุมัติหลังขอเปลี่ยนแปลงรอบนี้ -> อนุมัติใบสั่งซื้อ
    - อนุมัติครบแต่ไม่เข้าเงื่อนไขข้างบน หรือถูกยกเลิก/ไม่อนุมัติ -> เลิกรอ คงแบบร่าง (ผู้จัดซื้อไปแก้/ส่งอนุมัติเอง)
    - ยังอนุมัติไม่ครบ -> ไม่แตะ
    save() ทีละใบ (ไม่ใช้ update()) เพื่อให้ audit log ของใบสั่งซื้อบันทึกการเปลี่ยนแปลง
    ผู้เรียกต้องอยู่ใน transaction.atomic() เดียวกับตอนบันทึกสถานะของใบเปรียบเทียบ และล็อกแถวใบเปรียบเทียบไว้ก่อน
    (ลำดับล็อก: ใบเปรียบเทียบ -> ใบสั่งซื้อ เหมือน editPOItem / editPOApprove กัน deadlock)"""
    fully_approved = cp_fully_approved(cp)
    if not fully_approved and not cp_blocked(cp):
        return 0
    changed = 0
    for po in PurchaseOrder.objects.select_for_update().filter(cp=cp, is_wait_cp=True, is_cancel=False):
        if fully_approved and po_matches_cp(po, cp) and po_can_follow_cp_approval(po, cp):
            approve_po_by_cp(po, cp)
        else:
            po.is_wait_cp = False
            po.is_draft = True
            po.auto_approved_by_cp = False
        po.save()
        changed += 1
    return changed

