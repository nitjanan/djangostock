import datetime
import importlib
from decimal import Decimal

from django.contrib.auth.models import Group, User
from django.utils import timezone
from django.test import Client, TestCase, override_settings
from django.contrib.messages import get_messages
from django.urls import reverse

from stock.models import (
    BaseAddress,
    BaseApproveStatus,
    BaseBranchCompany,
    BaseCredit,
    BaseDelivery,
    BasePermission,
    BasePOType,
    BaseUnit,
    BaseVatType,
    BranchCompanyBaseAdress,
    ComparisonPrice,
    ComparisonPriceDistributor,
    ComparisonPriceItem,
    Distributor,
    Position,
    PositionBasePermission,
    PurchaseOrder,
    PurchaseOrderItem,
    PurchaseRequisition,
    Receive,
    ReceiveItem,
    Requisition,
    RequisitionItem,
    UserProfile,
)
from stock.po_follow_cp import (
    cp_final_approver,
    cp_fully_approved,
    po_matches_cp,
    selected_cpd,
    sole_special_approver,
)
from stock.views import copy_cp_price_and_items_to_po

#ฟังก์ชันเติมย้อนหลังอยู่ในไฟล์ migration เอง (ไม่พึ่งโค้ด runtime) ชื่อโมดูลขึ้นต้นด้วยตัวเลขจึง import ด้วย importlib
backfill_special_and_po_approver = importlib.import_module(
    'stock.migrations.0174_backfill_special_and_po_approver'
).backfill_special_and_po_approver


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class SpecialApproverTestCase(TestCase):
    """ผู้อนุมัติพิเศษ (CASCP) ของใบเปรียบเทียบราคายอดเกิน: ล็อกเมื่อมีคนเดียว และเติมย้อนหลัง"""

    def setUp(self):
        self.client = Client()
        self.organizer = User.objects.create_user(username='po_follow_org', password='password')
        self.examiner = User.objects.create_user(username='po_follow_exam', password='password')
        self.approver = User.objects.create_user(username='po_follow_appr', password='password')
        self.superuser = User.objects.create_superuser(username='po_follow_su', password='password')
        self.client.login(username='po_follow_org', password='password')
        session = self.client.session
        session['company_code'] = 'HO'
        session.save()

        self.branch = BaseBranchCompany.objects.create(id="1", code="HO", name="Head Office")
        self.vat_type = BaseVatType.objects.create(id="1", name="Vat 7%")
        self.address = BaseAddress.objects.create(name_th="Test Company", address="123 Test St")
        BranchCompanyBaseAdress.objects.create(branch_company=self.branch, address=self.address)
        self.credit = BaseCredit.objects.create(name="Cash")
        self.distributor = Distributor.objects.create(
            id="dist_po_follow", name="Test Distributor", credit=self.credit, vat_type=self.vat_type,
        )
        self.po_type = BasePOType.objects.create(id="po_type_follow", name="Standard PO")
        for i, name in ((1, "รอดำเนินการ"), (2, "อนุมัติ"), (3, "ไม่อนุมัติ"), (4, "ไม่ต้องอนุมัติ")):
            BaseApproveStatus.objects.create(id=i, name=name)

        self.cascp = BasePermission.objects.create(
            codename='CASCP', name='special', ap_amount_min=Decimal('200000'), ap_amount_max=Decimal('99999999'),
        )
        self.position = Position.objects.create(name='ประธาน')
        ppb = PositionBasePermission.objects.create(position=self.position)
        ppb.base_permission.add(self.cascp)
        ppb.branch_company.add(self.branch)
        self.president = self._make_holder('po_follow_president')

    def _make_holder(self, username):
        user = User.objects.create_user(username=username, password='password')
        profile = UserProfile.objects.create(user=user, position=self.position)
        profile.branch_company.add(self.branch)
        return user

    def _make_cp(self, amount, **kwargs):
        fields = dict(examiner_status_id=1, approver_status_id=1, is_draft=False)
        fields.update(kwargs)
        cp = ComparisonPrice.objects.create(
            organizer=self.organizer, branch_company=self.branch, address_company=self.address, **fields
        )
        ComparisonPriceDistributor.objects.create(
            cp=cp, distributor=self.distributor, credit=self.credit, vat_type=self.vat_type,
            total_price=amount, amount=amount, is_select=True,
        )
        return cp

    def _make_po(self, cp, ref_no, **kwargs):
        return PurchaseOrder.objects.create(
            cp=cp, vat_type=self.vat_type, ref_no=ref_no, distributor=self.distributor, credit=self.credit,
            stockman_user=self.organizer, branch_company=self.branch, address_company=self.address,
            po_type=self.po_type, approver_status_id=1, **kwargs
        )

    def test_sole_special_approver_one_holder(self):
        cp = self._make_cp(Decimal('250000'))
        self.assertEqual(sole_special_approver(cp), self.president)

    def test_sole_special_approver_two_holders_none(self):
        self._make_holder('po_follow_president2')
        cp = self._make_cp(Decimal('250000'))
        self.assertIsNone(sole_special_approver(cp))

    def test_save_special_cp_sets_special_approver(self):
        cp = self._make_cp(Decimal('250000'))
        response = self.client.post(reverse('printComparePricePO', args=(cp.id,)), {
            'btnSaveAndSend': '',
            'select_bidder': self.distributor.id,
            'address_company': self.address.id,
            'examiner_user': self.examiner.id,
            'approver_user': self.approver.id,
            'amount_diff': '0.00',
            'note': '',
        })
        self.assertEqual(response.status_code, 302)
        cp.refresh_from_db()
        self.assertTrue(cp.is_special_approve_cm)
        self.assertEqual(cp.special_approver_user, self.president)

    def test_request_cp_re_approve_keeps_special_approver(self):
        cp = self._make_cp(
            Decimal('250000'), is_special_approve_cm=True, special_approver_user=self.president,
            special_approver_status_id=2, examiner_status_id=2, approver_status_id=2,
        )
        client = Client()
        client.force_login(self.superuser)
        session = client.session
        session['company_code'] = 'HO'
        session.save()
        response = client.post(reverse('requestCPReApprove', args=(cp.id,)))
        self.assertEqual(response.status_code, 302)
        cp.refresh_from_db()
        self.assertEqual(cp.special_approver_user, self.president)
        self.assertEqual(cp.special_approver_status_id, 1)

    def test_backfill_fills_cp_and_po(self):
        special_cp = self._make_cp(Decimal('250000'), is_special_approve_cm=True, special_approver_status_id=1)
        normal_cp = self._make_cp(Decimal('1000'), approver_user=self.approver)
        cancelled_cp = self._make_cp(
            Decimal('250000'), is_special_approve_cm=True, special_approver_status_id=1, is_cancel=True,
        )
        po_special = self._make_po(special_cp, 'PO-FOLLOW-1')
        po_normal = self._make_po(normal_cp, 'PO-FOLLOW-2')

        result = backfill_special_and_po_approver(ComparisonPrice, PurchaseOrder, User, PositionBasePermission)

        self.assertEqual(result, (1, 2))
        special_cp.refresh_from_db()
        cancelled_cp.refresh_from_db()
        po_special.refresh_from_db()
        po_normal.refresh_from_db()
        self.assertEqual(special_cp.special_approver_user, self.president)
        self.assertIsNone(cancelled_cp.special_approver_user)
        self.assertEqual(po_special.approver_user, self.president)
        self.assertEqual(po_normal.approver_user, self.approver)

    def test_backfill_skips_cp_with_two_special_holders(self):
        self._make_holder('po_follow_president2')
        special_cp = self._make_cp(Decimal('250000'), is_special_approve_cm=True, special_approver_status_id=1)
        po_special = self._make_po(special_cp, 'PO-FOLLOW-3')

        result = backfill_special_and_po_approver(ComparisonPrice, PurchaseOrder, User, PositionBasePermission)

        self.assertEqual(result, (0, 0))
        special_cp.refresh_from_db()
        po_special.refresh_from_db()
        self.assertIsNone(special_cp.special_approver_user)
        self.assertIsNone(po_special.approver_user)

    def test_backfill_skips_po_of_cancelled_or_rejected_cp(self):
        cancelled_cp = self._make_cp(Decimal('1000'), approver_user=self.approver, is_cancel=True)
        rejected_cp = self._make_cp(Decimal('1000'), approver_user=self.approver, approver_status_id=3)
        exam_rejected_cp = self._make_cp(Decimal('1000'), approver_user=self.approver, examiner_status_id=3)
        special_rejected_cp = self._make_cp(
            Decimal('250000'), approver_user=self.approver, examiner_status_id=2, approver_status_id=2,
            is_special_approve_cm=True, special_approver_user=self.president, special_approver_status_id=3,
        )
        pos = [
            self._make_po(cancelled_cp, 'PO-FOLLOW-4'),
            self._make_po(rejected_cp, 'PO-FOLLOW-5'),
            self._make_po(exam_rejected_cp, 'PO-FOLLOW-6'),
            self._make_po(special_rejected_cp, 'PO-FOLLOW-7'),
        ]

        result = backfill_special_and_po_approver(ComparisonPrice, PurchaseOrder, User, PositionBasePermission)

        self.assertEqual(result, (0, 0))
        for po in pos:
            po.refresh_from_db()
            self.assertIsNone(po.approver_user, po.ref_no)


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class MatchTestCase(TestCase):
    """po_matches_cp / cp_fully_approved / cp_final_approver"""

    def setUp(self):
        self.organizer = User.objects.create_user(username='match_org', password='password')
        self.special = User.objects.create_user(username='match_special', password='password')
        self.approver = User.objects.create_user(username='match_appr', password='password')
        self.branch = BaseBranchCompany.objects.create(id="1", code="HO", name="Head Office")
        self.vat_type = BaseVatType.objects.create(id="1", name="Vat 7%")
        self.vat_type2 = BaseVatType.objects.create(id="2", name="No Vat")
        self.address = BaseAddress.objects.create(name_th="Test Company", address="123 Test St")
        self.credit = BaseCredit.objects.create(name="Cash")
        self.distributor = Distributor.objects.create(
            id="dist_match_1", name="Dist 1", credit=self.credit, vat_type=self.vat_type,
        )
        self.distributor2 = Distributor.objects.create(
            id="dist_match_2", name="Dist 2", credit=self.credit, vat_type=self.vat_type,
        )
        self.po_type = BasePOType.objects.create(id="po_type_match", name="Standard PO")
        for i, name in ((1, "รอดำเนินการ"), (2, "อนุมัติ"), (3, "ไม่อนุมัติ"), (4, "ไม่ต้องอนุมัติ")):
            BaseApproveStatus.objects.create(id=i, name=name)
        self.unit = BaseUnit.objects.create(name="ชิ้น")
        self.ri1 = RequisitionItem.objects.create(requisition_id=1, product_name='A')
        self.ri2 = RequisitionItem.objects.create(requisition_id=1, product_name='B')

        self.cp = ComparisonPrice.objects.create(
            organizer=self.organizer, branch_company=self.branch, address_company=self.address,
            examiner_status_id=2, approver_status_id=2, is_draft=False,
            select_bidder=self.distributor, approver_user=self.approver,
        )
        self.cpd = ComparisonPriceDistributor.objects.create(
            cp=self.cp, distributor=self.distributor, credit=self.credit, vat_type=self.vat_type,
            total_price=Decimal('300.00'), discount='0', total_after_discount=Decimal('300.00'),
            vat=Decimal('21.00'), amount=Decimal('321.00'), freight=Decimal('0.00'), is_select=True,
        )
        for ri, price in ((self.ri1, '100.00'), (self.ri2, '200.00')):
            ComparisonPriceItem.objects.create(
                cp=self.cp.id, bidder=self.cpd, item=ri, quantity=Decimal('1'), unit=self.unit,
                unit_price=Decimal(price), discount='0', price=Decimal(price),
            )
        self.po = PurchaseOrder.objects.create(
            cp=self.cp, vat_type=self.vat_type, ref_no='PO-MATCH-1', distributor=self.distributor,
            credit=self.credit, stockman_user=self.organizer, branch_company=self.branch,
            address_company=self.address, po_type=self.po_type, approver_status_id=1,
        )
        copy_cp_price_and_items_to_po(self.po, self.cp)
        self.po.refresh_from_db()

    def test_copied_po_matches(self):
        self.assertTrue(po_matches_cp(self.po, self.cp))

    def test_selected_cpd(self):
        self.assertEqual(selected_cpd(self.cp), self.cpd)
        self.cp.select_bidder = self.distributor2
        self.assertIsNone(selected_cpd(self.cp))
        self.assertFalse(po_matches_cp(self.po, self.cp))

    def test_one_line_price_differs(self):
        poi = PurchaseOrderItem.objects.filter(po=self.po).first()
        poi.price = Decimal('99.00')
        poi.save()
        self.assertFalse(po_matches_cp(self.po, self.cp))

    def test_extra_line(self):
        PurchaseOrderItem.objects.create(
            po=self.po, item=self.ri1, quantity=Decimal('1'), unit=self.unit,
            unit_price=Decimal('5'), discount='0', price=Decimal('5.00'),
        )
        self.assertFalse(po_matches_cp(self.po, self.cp))

    def test_other_distributor(self):
        self.po.distributor = self.distributor2
        self.po.save()
        self.assertFalse(po_matches_cp(self.po, self.cp))

    def test_other_vat_type(self):
        self.po.vat_type = self.vat_type2
        self.po.save()
        self.assertFalse(po_matches_cp(self.po, self.cp))

    def test_line_order_ignored(self):
        rows = list(PurchaseOrderItem.objects.filter(po=self.po).order_by('id'))
        data = [(r.item, r.quantity, r.unit, r.unit_price, r.discount, r.price) for r in rows]
        PurchaseOrderItem.objects.filter(po=self.po).delete()
        for item, qty, unit, up, disc, price in reversed(data):
            PurchaseOrderItem.objects.create(
                po=self.po, item=item, quantity=qty, unit=unit, unit_price=up, discount=disc, price=price,
            )
        self.assertTrue(po_matches_cp(self.po, self.cp))

    def test_none_discount_equals_zero(self):
        self.po.discount = None
        self.po.save()
        self.cpd.discount = 0
        self.cpd.save()
        self.assertTrue(po_matches_cp(self.po, self.cp))

    def test_cp_without_items_does_not_match(self):
        #ร้านที่เลือกไม่มีรายการ: ว่างเท่ากับว่างห้ามนับว่าตรง (ตรงแล้วอนุมัติอัตโนมัติ)
        ComparisonPriceItem.objects.filter(bidder=self.cpd).delete()
        PurchaseOrderItem.objects.filter(po=self.po).delete()
        self.assertFalse(po_matches_cp(self.po, self.cp))

    def test_cp_fully_approved_normal(self):
        self.assertTrue(cp_fully_approved(self.cp))
        self.assertEqual(cp_final_approver(self.cp), self.approver)

    def test_cp_fully_approved_special(self):
        self.cp.is_special_approve_cm = True
        self.cp.special_approver_user = self.special
        self.cp.special_approver_status_id = 1
        self.cp.save()
        self.assertFalse(cp_fully_approved(self.cp))
        self.cp.special_approver_status_id = 2
        self.cp.save()
        self.assertTrue(cp_fully_approved(self.cp))
        self.assertEqual(cp_final_approver(self.cp), self.special)

    def test_cp_draft_not_approved(self):
        self.cp.is_draft = True
        self.assertFalse(cp_fully_approved(self.cp))

    def test_cp_cancel_not_approved(self):
        self.cp.is_cancel = True
        self.assertFalse(cp_fully_approved(self.cp))


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class SubmitFollowCPTestCase(TestCase):
    """editPOItem: บันทึกและส่งอนุมัติใบสั่งซื้อฉบับแก้ไขที่มาจากใบเปรียบเทียบราคา"""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='submit_follow_user', password='password')
        self.cp_approver = User.objects.create_user(username='submit_follow_cp_appr', password='password')
        self.client.login(username='submit_follow_user', password='password')
        session = self.client.session
        session['company_code'] = 'HO'
        session.save()

        self.branch = BaseBranchCompany.objects.create(id="1", code="HO", name="Head Office")
        self.vat_type = BaseVatType.objects.create(id="1", name="Vat 7%")
        self.address = BaseAddress.objects.create(name_th="Test Company", address="123 Test St")
        BranchCompanyBaseAdress.objects.create(branch_company=self.branch, address=self.address)
        self.credit = BaseCredit.objects.create(name="Cash")
        self.distributor = Distributor.objects.create(
            id="dist_submit_follow", name="Test Distributor", credit=self.credit, vat_type=self.vat_type,
        )
        self.po_type = BasePOType.objects.create(id="po_type_submit_follow", name="Standard PO")
        self.unit = BaseUnit.objects.create(name="ชิ้น")
        self.delivery = BaseDelivery.objects.create(name="คลังสินค้า")
        for i, name in ((1, "รอดำเนินการ"), (2, "อนุมัติ"), (3, "ไม่อนุมัติ"), (4, "ไม่ต้องอนุมัติ")):
            BaseApproveStatus.objects.create(id=i, name=name)
        group, _ = Group.objects.get_or_create(name='ผู้อนุมัติ')
        self.user.groups.add(group)

        #สิทธิอนุมัติใบสั่งซื้อ (CAAPO) ให้ผู้ใช้ที่ login
        self.position = Position.objects.create(name='ผู้อนุมัติใบสั่งซื้อ')
        self.caapo = BasePermission.objects.create(name='can approve PO', codename='CAAPO', codename_th='อนุมัติใบสั่งซื้อ')
        ppb = PositionBasePermission.objects.create(position=self.position)
        ppb.base_permission.add(self.caapo)
        ppb.branch_company.add(self.branch)
        profile = UserProfile.objects.create(user=self.user, position=self.position)
        profile.branch_company.add(self.branch)

        self.requisit = Requisition.objects.create(
            purchase_requisition_id=1, pr_ref_no="PR-SUBMIT-001", name=self.user,
            chief_approve_user_name=self.user, supplies_approve_user_name=self.user, branch_company=self.branch,
        )
        PurchaseRequisition.objects.create(requisition=self.requisit, branch_company=self.branch)
        self.req_item = RequisitionItem.objects.create(
            requisition_id=1, requisit=self.requisit, product_name='Item 1', quantity=5, quantity_pr=5,
        )
        self.cp = ComparisonPrice.objects.create(
            organizer=self.user, branch_company=self.branch, address_company=self.address,
            select_bidder=self.distributor, approver_user=self.cp_approver, ref_no='CP-SUBMIT-1',
            examiner_status_id=2, approver_status_id=2, is_draft=False, approver_update=timezone.now(),
        )
        self.cpd = ComparisonPriceDistributor.objects.create(
            cp=self.cp, distributor=self.distributor, credit=self.credit, vat_type=self.vat_type,
            total_price=Decimal('100.00'), discount='0', total_after_discount=Decimal('100.00'),
            vat=Decimal('7.00'), amount=Decimal('107.00'), freight=Decimal('0.00'), is_select=True,
        )
        ComparisonPriceItem.objects.create(
            cp=self.cp.id, bidder=self.cpd, item=self.req_item, quantity=Decimal('5'), unit=self.unit,
            unit_price=Decimal('20'), discount='0', price=Decimal('100.00'),
        )
        self.po = PurchaseOrder.objects.create(
            cp=self.cp, vat_type=self.vat_type, ref_no='PO-SUBMIT-1', distributor=self.distributor,
            credit=self.credit, stockman_user=self.user, approver_user=self.user, branch_company=self.branch,
            address_company=self.address, po_type=self.po_type, approver_status_id=1, is_draft=True,
            due_receive_update=datetime.date(2026, 7, 20),
        )
        copy_cp_price_and_items_to_po(self.po, self.cp)
        self.po.refresh_from_db()
        self.item = PurchaseOrderItem.objects.get(po=self.po)

    def _revise(self, po=None, requested_at=None):
        """สถานะหลัง requestPOReApprove: ฉบับแก้ไข รออนุมัติ แบบร่าง
        ค่าเริ่มต้น: ขอเปลี่ยนแปลงก่อนที่ใบเปรียบเทียบจะอนุมัติครบ (ใบเปรียบเทียบอนุมัติในรอบนี้)"""
        po = po or self.po
        po.re_approve_requested_at = requested_at or (timezone.now() - datetime.timedelta(hours=1))
        po.is_re_approve = True
        po.approver_status_id = 1
        po.is_draft = True
        po.save()

    def _url(self, po=None):
        po = po or self.po
        return reverse('editPOItem', kwargs={'po_id': po.id, 'isFromPR': 'False', 'isReApprove': 'True'})

    def _post_data(self, quantity='5.0000', unit_price='20.0000', price='100.00', total='100.00',
                   vat='7.00', amount='107.00', draft=False):
        """ค่าเริ่มต้นตรงกับร้านที่เลือกในใบเปรียบเทียบ"""
        data = {
            'purchaseorderitem_set-TOTAL_FORMS': '1',
            'purchaseorderitem_set-INITIAL_FORMS': '1',
            'purchaseorderitem_set-MIN_NUM_FORMS': '0',
            'purchaseorderitem_set-MAX_NUM_FORMS': '1000',
            'purchaseorderitem_set-0-id': self.item.id,
            'purchaseorderitem_set-0-po': self.po.id,
            'purchaseorderitem_set-0-item': self.req_item.id,
            'purchaseorderitem_set-0-quantity': quantity,
            'purchaseorderitem_set-0-unit': self.unit.id,
            'purchaseorderitem_set-0-unit_price': unit_price,
            'purchaseorderitem_set-0-discount': '0',
            'purchaseorderitem_set-0-price': price,
            'total_price': total,
            'discount': '0',
            'total_after_discount': total,
            'freight': '0.00',
            'vat': vat,
            'amount': amount,
            'note': '',
            'delivery': self.delivery.id,
            'distributor': self.distributor.id,
            'credit': self.credit.id,
            'shipping': 'EMS',
            'vat_type': self.vat_type.id,
            'address_company': self.address.id,
            'approver_user': self.user.id,
            'due_receive_update': '2026-08-25',
            'po_type': self.po_type.id,
            'price_rate': 5,
            'quantity_rate': 5,
            'service_rate': 5,
            'safety_rate': 5,
            'counsel': 'ok',
        }
        if draft:
            data['save_draft'] = '1'
        return data

    def _mismatch_data(self, draft=False):
        """ค่าที่ต่างจากใบเปรียบเทียบ (ใบจากใบเปรียบเทียบล็อกรายการ/ราคา ค่าที่ส่งมาจึงไม่ถูกบันทึก)"""
        return self._post_data(quantity='2.0000', unit_price='50.0000', price='100.00', draft=draft)

    def _change_cp_price(self):
        """แก้ราคาในใบเปรียบเทียบ (5 x 30 = 160.50) ใบสั่งซื้อเดิม (5 x 20 = 107) จึงไม่ตรงกับใบเปรียบเทียบ"""
        ComparisonPriceDistributor.objects.filter(pk=self.cpd.pk).update(
            total_price=Decimal('150.00'), total_after_discount=Decimal('150.00'),
            vat=Decimal('10.50'), amount=Decimal('160.50'),
        )
        ComparisonPriceItem.objects.filter(bidder=self.cpd).update(unit_price=Decimal('30'), price=Decimal('150.00'))

    def _assert_nothing_saved(self):
        self.po.refresh_from_db()
        self.item.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 1)
        self.assertTrue(self.po.is_draft)
        self.assertFalse(self.po.is_wait_cp)
        self.assertEqual(self.item.quantity, Decimal('5.0000'))
        self.assertEqual(self.item.unit_price, Decimal('20.0000'))
        self.assertEqual(self.po.amount, Decimal('107.00'))

    def _messages(self, response):
        return [str(m) for m in response.context['messages']]

    def test_cp_approved_and_match_auto_approves(self):
        self._revise()
        response = self.client.post(self._url(), data=self._post_data())
        self.assertEqual(response.status_code, 302)
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 2)
        self.assertEqual(self.po.approver_user, self.cp_approver)
        self.assertIsNotNone(self.po.approver_update)
        self.assertFalse(self.po.is_draft)
        self.assertFalse(self.po.is_wait_cp)

    def test_cp_approved_mismatch_sent_to_approver(self):
        self._change_cp_price()
        self._revise()
        response = self.client.post(self._url(), data=self._mismatch_data())
        self.assertEqual(response.status_code, 302)
        self.po.refresh_from_db()
        self.item.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 1)
        self.assertFalse(self.po.is_draft)
        self.assertFalse(self.po.is_wait_cp)
        #รายการล็อกตามใบเปรียบเทียบ ค่าที่ส่งมาไม่ถูกบันทึก
        self.assertEqual(self.item.quantity, Decimal('5.0000'))

    def test_posted_item_changes_ignored_po_still_follows_cp(self):
        #ส่งค่ารายการ/ราคาที่ต่างจากใบเปรียบเทียบมา แต่ใบล็อกไว้ จึงยังตรงกับใบเปรียบเทียบ -> รอใบเปรียบเทียบ
        self.cp.approver_status_id = 1
        self.cp.save()
        self._revise()
        response = self.client.post(self._url(), data=self._mismatch_data())
        self.assertEqual(response.status_code, 302)
        self.po.refresh_from_db()
        self.item.refresh_from_db()
        self.assertTrue(self.po.is_wait_cp)
        self.assertEqual(self.item.quantity, Decimal('5.0000'))
        self.assertEqual(self.po.amount, Decimal('107.00'))

    def test_cp_pending_and_match_waits(self):
        self.cp.approver_status_id = 1
        self.cp.save()
        self._revise()
        response = self.client.post(self._url(), data=self._post_data())
        self.assertEqual(response.status_code, 302)
        self.po.refresh_from_db()
        self.assertTrue(self.po.is_wait_cp)
        self.assertTrue(self.po.is_draft)
        self.assertEqual(self.po.approver_status_id, 1)

    def test_cp_pending_mismatch_blocked(self):
        self._change_cp_price()
        self.cp.approver_status_id = 1
        self.cp.save()
        self._revise()
        response = self.client.post(self._url(), data=self._mismatch_data())
        self.assertEqual(response.status_code, 200)
        self.assertTrue(any('ไม่ตรงกับใบเปรียบเทียบ' in m for m in self._messages(response)))
        self._assert_nothing_saved()

    def test_cp_rejected_blocked(self):
        self.cp.approver_status_id = 3
        self.cp.save()
        self._revise()
        response = self.client.post(self._url(), data=self._post_data())
        self.assertEqual(response.status_code, 200)
        self.assertTrue(any('CP-SUBMIT-1' in m and 'ไม่อนุมัติหรือถูกยกเลิก' in m for m in self._messages(response)))
        self._assert_nothing_saved()

    def test_cp_cancelled_blocked(self):
        self.cp.is_cancel = True
        self.cp.save()
        self._revise()
        response = self.client.post(self._url(), data=self._post_data())
        self.assertEqual(response.status_code, 200)
        self._assert_nothing_saved()

    def test_cp_special_rejected_blocked(self):
        self.cp.is_special_approve_cm = True
        self.cp.special_approver_status_id = 3
        self.cp.save()
        self._revise()
        response = self.client.post(self._url(), data=self._post_data())
        self.assertEqual(response.status_code, 200)
        self._assert_nothing_saved()

    def test_save_draft_clears_wait(self):
        self.cp.approver_status_id = 1
        self.cp.save()
        self._revise()
        self.po.is_wait_cp = True
        self.po.save()
        response = self.client.post(self._url(), data=self._mismatch_data(draft=True))
        self.assertEqual(response.status_code, 302)
        self.po.refresh_from_db()
        self.assertFalse(self.po.is_wait_cp)
        self.assertTrue(self.po.is_draft)

    def test_waiting_po_hidden_from_approver(self):
        self.cp.approver_status_id = 1
        self.cp.save()
        self._revise()
        self.client.post(self._url(), data=self._post_data())
        self.po.refresh_from_db()
        self.assertTrue(self.po.is_wait_cp)
        #ผู้อนุมัติของใบสั่งซื้อ (อนุมัติได้ถ้าใบไม่ใช่แบบร่าง) ไม่เห็นใบที่รอใบเปรียบเทียบ
        response = self.client.get(reverse('viewPOApprove'))
        self.assertNotContains(response, 'PO-SUBMIT-1')
        approve_url = reverse('editPOApprove', kwargs={'po_id': self.po.id, 'isFromHome': 'False'})
        self.client.post(approve_url, data={'status': 'อนุมัติ'})
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 1)
        #เทียบกับใบเดียวกันที่ไม่ใช่แบบร่าง: ผู้อนุมัติเห็นและอนุมัติได้ (เมื่อใบเปรียบเทียบอนุมัติครบแล้ว)
        PurchaseOrder.objects.filter(pk=self.po.pk).update(is_draft=False, is_wait_cp=False)
        self.cp.approver_status_id = 2
        self.cp.save()
        self.assertContains(self.client.get(reverse('viewPOApprove')), 'PO-SUBMIT-1')
        self.client.post(approve_url, data={'status': 'อนุมัติ'})
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 2)

    def test_new_po_from_cp_unchanged(self):
        #ใบใหม่จากใบเปรียบเทียบ (ไม่ใช่ฉบับแก้ไข) ยังอนุมัติอัตโนมัติผ่าน auto_approve_po_from_cp เดิม
        url = reverse('editPOItem', kwargs={'po_id': self.po.id, 'isFromPR': 'False', 'isReApprove': 'False'})
        response = self.client.post(url, data=self._post_data())
        self.assertEqual(response.status_code, 302)
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 2)
        self.assertFalse(self.po.is_draft)
        self.assertFalse(self.po.is_wait_cp)

    def test_rejected_po_resubmitted_without_cp_change_goes_to_approver(self):
        #ใบเปรียบเทียบอนุมัติก่อนที่ใบสั่งซื้อจะขอเปลี่ยนแปลง ใบตรงกัน -> ต้องส่งให้ผู้อนุมัติใบสั่งซื้อ ไม่อนุมัติเอง
        self._revise(requested_at=timezone.now() + datetime.timedelta(hours=1))
        response = self.client.post(self._url(), data=self._post_data())
        self.assertEqual(response.status_code, 302)
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 1)
        self.assertFalse(self.po.is_draft)
        self.assertFalse(self.po.auto_approved_by_cp)

    def test_cp_approved_after_po_revision_auto_approves(self):
        self._revise()
        response = self.client.post(self._url(), data=self._post_data())
        self.assertEqual(response.status_code, 302)
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 2)
        self.assertTrue(self.po.auto_approved_by_cp)

    def test_request_po_re_approve_sets_requested_at(self):
        PurchaseOrder.objects.filter(pk=self.po.pk).update(
            approver_status_id=3, is_draft=False, auto_approved_by_cp=True, is_re_approve=False,
        )
        User.objects.filter(pk=self.user.pk).update(is_superuser=True)
        before = timezone.now()
        response = self.client.post(reverse('requestPOReApprove', kwargs={'po_id': self.po.id}))
        self.assertEqual(response.status_code, 302)
        self.po.refresh_from_db()
        self.assertTrue(self.po.is_re_approve)
        self.assertIsNotNone(self.po.re_approve_requested_at)
        self.assertGreaterEqual(self.po.re_approve_requested_at, before)
        self.assertFalse(self.po.auto_approved_by_cp)

    def test_cp_without_final_approver_goes_to_approver(self):
        ComparisonPrice.objects.filter(pk=self.cp.pk).update(approver_user=None)
        self._revise()
        response = self.client.post(self._url(), data=self._post_data())
        self.assertEqual(response.status_code, 302)
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 1)
        self.assertFalse(self.po.is_draft)
        self.assertFalse(self.po.auto_approved_by_cp)

    def test_special_cp_auto_approve_uses_special_approver(self):
        special = User.objects.create_user(username='submit_follow_special', password='password')
        ComparisonPrice.objects.filter(pk=self.cp.pk).update(
            is_special_approve_cm=True, special_approver_user=special, special_approver_status_id=2,
            special_approver_update=timezone.now(),
        )
        self._revise()
        response = self.client.post(self._url(), data=self._post_data())
        self.assertEqual(response.status_code, 302)
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 2)
        self.assertEqual(self.po.approver_user, special)


    def _approve_url(self):
        return reverse('editPOApprove', kwargs={'po_id': self.po.id, 'isFromHome': 'False'})

    def _in_approver_queue(self):
        """ฉบับแก้ไขที่ส่งให้ผู้อนุมัติใบสั่งซื้อแล้ว (ไม่ใช่แบบร่าง) ผู้อนุมัติคือผู้ใช้ที่ login"""
        self._revise()
        PurchaseOrder.objects.filter(pk=self.po.pk).update(is_draft=False, approver_user=self.user)

    def test_approve_blocked_when_cp_not_approved(self):
        self._in_approver_queue()
        #ใบเปรียบเทียบถูกขอเปลี่ยนแปลง (requestCPReApprove) กลับเป็นรออนุมัติ
        ComparisonPrice.objects.filter(pk=self.cp.pk).update(approver_status_id=1, examiner_status_id=1)
        response = self.client.get(self._approve_url())
        self.assertContains(response, 'ยังอนุมัติไม่ได้ ใบเปรียบเทียบราคา CP-SUBMIT-1 ยังไม่อนุมัติครบ')
        response = self.client.post(self._approve_url(), data={'status': 'อนุมัติ'})
        self.assertEqual(response.status_code, 302)
        self.assertIn('ยังอนุมัติไม่ได้ ใบเปรียบเทียบราคา CP-SUBMIT-1 ยังไม่อนุมัติครบ',
                      [str(m) for m in get_messages(response.wsgi_request)])
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 1)
        self.assertIsNone(self.po.approver_update)

    def test_reject_allowed_when_cp_not_approved(self):
        self._in_approver_queue()
        ComparisonPrice.objects.filter(pk=self.cp.pk).update(approver_status_id=1)
        response = self.client.post(self._approve_url(), data={'status': 'ไม่อนุมัติ', 'reject_reason': 'รอใบเปรียบเทียบ'})
        self.assertEqual(response.status_code, 302)
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 3)
        self.assertEqual(self.po.reject_reason, 'รอใบเปรียบเทียบ')

    def test_approve_allowed_when_cp_approved(self):
        self._in_approver_queue()
        response = self.client.get(self._approve_url())
        self.assertNotContains(response, 'ยังอนุมัติไม่ได้ ใบเปรียบเทียบราคา')
        response = self.client.post(self._approve_url(), data={'status': 'อนุมัติ'})
        self.assertEqual(response.status_code, 302)
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 2)
        self.assertEqual(self.po.approver_user, self.user)

    def test_null_requested_at_never_waits(self):
        #ฉบับแก้ไขเก่า (ก่อนมี re_approve_requested_at) + ใบเปรียบเทียบรออนุมัติ + ตรงกัน -> ส่งให้ผู้อนุมัติ ไม่รอ
        self.cp.approver_status_id = 1
        self.cp.save()
        self._revise()
        PurchaseOrder.objects.filter(pk=self.po.pk).update(re_approve_requested_at=None)
        response = self.client.post(self._url(), data=self._post_data())
        self.assertEqual(response.status_code, 302)
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 1)
        self.assertFalse(self.po.is_draft)
        self.assertFalse(self.po.is_wait_cp)
        self.assertFalse(self.po.auto_approved_by_cp)

    def test_null_requested_at_cp_approved_goes_to_approver(self):
        self._revise()
        PurchaseOrder.objects.filter(pk=self.po.pk).update(re_approve_requested_at=None)
        #ก่อนส่ง: แจ้งว่าใบเปรียบเทียบอนุมัติแล้ว ต้องส่งให้ผู้อนุมัติใบสั่งซื้อ
        response = self.client.get(self._url())
        self.assertContains(response, 'ใบเปรียบเทียบราคาอนุมัติแล้ว กดบันทึกและส่งอนุมัติเพื่อส่งให้ผู้อนุมัติใบสั่งซื้อ')
        response = self.client.post(self._url(), data=self._post_data())
        self.assertEqual(response.status_code, 302)
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 1)
        self.assertFalse(self.po.is_draft)
        self.assertFalse(self.po.is_wait_cp)
        self.assertFalse(self.po.auto_approved_by_cp)

    def test_no_send_info_when_cp_approved_during_revision(self):
        #ใบเปรียบเทียบอนุมัติในรอบนี้ ส่งแล้วจะอนุมัติอัตโนมัติ ไม่ต้องแจ้ง
        self._revise()
        response = self.client.get(self._url())
        self.assertNotContains(response, 'กดบันทึกและส่งอนุมัติเพื่อส่งให้ผู้อนุมัติใบสั่งซื้อ')

    def test_cp_rejected_alert_text(self):
        self.cp.approver_status_id = 3
        self.cp.save()
        self._revise()
        response = self.client.get(self._url())
        self.assertContains(response, 'ใบเปรียบเทียบราคา CP-SUBMIT-1 ไม่อนุมัติหรือถูกยกเลิก')
        self.assertNotContains(response, 'ใบเปรียบเทียบราคา CP-SUBMIT-1 ยังไม่อนุมัติ')

    def test_cp_pending_alert_text(self):
        self.cp.approver_status_id = 1
        self.cp.save()
        self._revise()
        response = self.client.get(self._url())
        self.assertContains(response, 'ใบเปรียบเทียบราคา CP-SUBMIT-1 ยังไม่อนุมัติ')
        self.assertNotContains(response, 'ไม่อนุมัติหรือถูกยกเลิก')


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class SettleWaitingTestCase(TestCase):
    """ใบเปรียบเทียบเปลี่ยนสถานะ (อนุมัติ/ไม่อนุมัติ/ยกเลิก) แล้วปล่อยหรือคืนใบสั่งซื้อฉบับแก้ไขที่รออยู่"""

    def setUp(self):
        self.organizer = User.objects.create_user(username='settle_org', password='password')
        self.examiner = User.objects.create_user(username='settle_exam', password='password')
        self.approver = User.objects.create_user(username='settle_appr', password='password')
        self.branch = BaseBranchCompany.objects.create(id="1", code="HO", name="Head Office")
        self.vat_type = BaseVatType.objects.create(id="1", name="Vat 7%")
        self.address = BaseAddress.objects.create(name_th="Test Company", address="123 Test St")
        BranchCompanyBaseAdress.objects.create(branch_company=self.branch, address=self.address)
        self.credit = BaseCredit.objects.create(name="Cash")
        self.distributor = Distributor.objects.create(
            id="dist_settle", name="Test Distributor", credit=self.credit, vat_type=self.vat_type,
        )
        self.po_type = BasePOType.objects.create(id="po_type_settle", name="Standard PO")
        self.unit = BaseUnit.objects.create(name="ชิ้น")
        for i, name in ((1, "รอดำเนินการ"), (2, "อนุมัติ"), (3, "ไม่อนุมัติ"), (4, "ไม่ต้องอนุมัติ")):
            BaseApproveStatus.objects.create(id=i, name=name)
        self.requisit = Requisition.objects.create(
            purchase_requisition_id=1, pr_ref_no="PR-SETTLE-001", name=self.organizer,
            chief_approve_user_name=self.organizer, supplies_approve_user_name=self.organizer, branch_company=self.branch,
        )
        PurchaseRequisition.objects.create(requisition=self.requisit, branch_company=self.branch)
        self.req_item = RequisitionItem.objects.create(
            requisition_id=1, requisit=self.requisit, product_name='Item 1', quantity=5, quantity_pr=5,
        )
        self.cascp = BasePermission.objects.create(
            codename='CASCP', name='special', ap_amount_min=Decimal('50'), ap_amount_max=Decimal('99999999'),
        )
        #ใบเปรียบเทียบที่ตรวจสอบแล้ว รอผู้อนุมัติ
        self.cp = ComparisonPrice.objects.create(
            organizer=self.organizer, branch_company=self.branch, address_company=self.address,
            select_bidder=self.distributor, examiner_user=self.examiner, approver_user=self.approver,
            ref_no='CP-SETTLE-1', examiner_status_id=2, approver_status_id=1, is_draft=False,
        )
        self.cpd = ComparisonPriceDistributor.objects.create(
            cp=self.cp, distributor=self.distributor, credit=self.credit, vat_type=self.vat_type,
            total_price=Decimal('100.00'), discount='0', total_after_discount=Decimal('100.00'),
            vat=Decimal('7.00'), amount=Decimal('107.00'), freight=Decimal('0.00'), is_select=True,
        )
        ComparisonPriceItem.objects.create(
            cp=self.cp.id, bidder=self.cpd, item=self.req_item, quantity=Decimal('5'), unit=self.unit,
            unit_price=Decimal('20'), discount='0', price=Decimal('100.00'),
        )
        #ใบสั่งซื้อฉบับแก้ไขที่ตรงกับใบเปรียบเทียบ และรอใบเปรียบเทียบอนุมัติ
        self.po = PurchaseOrder.objects.create(
            cp=self.cp, vat_type=self.vat_type, ref_no='PO-SETTLE-1', distributor=self.distributor,
            credit=self.credit, stockman_user=self.organizer, branch_company=self.branch,
            address_company=self.address, po_type=self.po_type, approver_status_id=1, is_draft=True,
            is_re_approve=True, is_wait_cp=True, due_receive_update=datetime.date(2026, 7, 20),
            re_approve_requested_at=timezone.now() - datetime.timedelta(hours=1),
        )
        copy_cp_price_and_items_to_po(self.po, self.cp)
        self.po.refresh_from_db()

    def _client(self, user):
        client = Client()
        client.force_login(user)
        session = client.session
        session['company_code'] = 'HO'
        session.save()
        return client

    def _decide(self, user, status='อนุมัติ', reason=''):
        data = {'status': status}
        if reason:
            data['reject_reason'] = reason
        response = self._client(user).post(reverse('printCPApprove', args=(self.cp.id, 'False')), data=data)
        self.assertEqual(response.status_code, 302)
        self.cp.refresh_from_db()
        self.po.refresh_from_db()

    def _make_special(self):
        position = Position.objects.create(name='ประธาน')
        ppb = PositionBasePermission.objects.create(position=position)
        ppb.base_permission.add(self.cascp)
        ppb.branch_company.add(self.branch)
        special = User.objects.create_user(username='settle_special', password='password')
        UserProfile.objects.create(user=special, position=position).branch_company.add(self.branch)
        self.cp.is_special_approve_cm = True
        self.cp.special_approver_user = special
        self.cp.special_approver_status_id = 1
        self.cp.save()
        return special

    def test_cp_final_approve_releases_po(self):
        self._decide(self.approver)
        self.assertEqual(self.cp.approver_status_id, 2)
        self.assertEqual(self.po.approver_status_id, 2)
        self.assertEqual(self.po.approver_user, self.approver)
        self.assertIsNotNone(self.po.approver_update)
        self.assertFalse(self.po.is_wait_cp)
        self.assertFalse(self.po.is_draft)
        self.assertTrue(self.po.auto_approved_by_cp)

    def test_special_cp_waits_for_special_step(self):
        special = self._make_special()
        self._decide(self.approver)
        self.assertEqual(self.cp.approver_status_id, 2)
        self.assertEqual(self.po.approver_status_id, 1)
        self.assertTrue(self.po.is_wait_cp)
        self.assertTrue(self.po.is_draft)
        self._decide(special)
        self.assertEqual(self.cp.special_approver_status_id, 2)
        self.assertEqual(self.po.approver_status_id, 2)
        self.assertEqual(self.po.approver_user, special)
        self.assertFalse(self.po.is_wait_cp)
        self.assertFalse(self.po.is_draft)
        self.assertTrue(self.po.auto_approved_by_cp)

    def test_cp_rejected_returns_po_to_draft(self):
        self._decide(self.approver, status='ไม่อนุมัติ', reason='ราคาแพง')
        self.assertEqual(self.cp.approver_status_id, 3)
        self.assertEqual(self.po.approver_status_id, 1)
        self.assertFalse(self.po.is_wait_cp)
        self.assertTrue(self.po.is_draft)
        self.assertFalse(self.po.auto_approved_by_cp)

    def test_cp_cancelled_returns_po_to_draft(self):
        url = reverse('showComparePricePO', kwargs={'cp_id': self.cp.id, 'mode': 1})
        response = self._client(self.organizer).post(url, data={'btnformCancelCP': '', 'cancel_reason': 'ยกเลิก'})
        self.assertEqual(response.status_code, 302)
        self.cp.refresh_from_db()
        self.po.refresh_from_db()
        self.assertTrue(self.cp.is_cancel)
        self.assertEqual(self.po.approver_status_id, 1)
        self.assertFalse(self.po.is_wait_cp)
        self.assertTrue(self.po.is_draft)
        self.assertFalse(self.po.auto_approved_by_cp)

    def test_cp_changed_after_wait_does_not_auto_approve(self):
        ComparisonPriceDistributor.objects.filter(pk=self.cpd.pk).update(
            total_price=Decimal('200.00'), total_after_discount=Decimal('200.00'),
            vat=Decimal('14.00'), amount=Decimal('214.00'),
        )
        ComparisonPriceItem.objects.filter(bidder=self.cpd).update(unit_price=Decimal('40'), price=Decimal('200.00'))
        self._decide(self.approver)
        self.assertEqual(self.cp.approver_status_id, 2)
        self.assertEqual(self.po.approver_status_id, 1)
        self.assertFalse(self.po.is_wait_cp)
        self.assertTrue(self.po.is_draft)
        self.assertFalse(self.po.auto_approved_by_cp)

    def test_cp_pending_step_leaves_po_waiting(self):
        #ผู้ตรวจสอบยังไม่ตรวจ ผู้อนุมัติอนุมัติแล้วก็ยังไม่ครบ
        self.cp.examiner_status_id = 1
        self.cp.save()
        self._decide(self.approver)
        self.assertEqual(self.po.approver_status_id, 1)
        self.assertTrue(self.po.is_wait_cp)
        self.assertTrue(self.po.is_draft)

    def test_po_of_other_cp_and_cancelled_po_untouched(self):
        other_cp = ComparisonPrice.objects.create(
            organizer=self.organizer, branch_company=self.branch, address_company=self.address,
            examiner_status_id=1, approver_status_id=1, is_draft=False,
        )
        other_po = PurchaseOrder.objects.create(
            cp=other_cp, vat_type=self.vat_type, ref_no='PO-SETTLE-2', distributor=self.distributor,
            credit=self.credit, branch_company=self.branch, address_company=self.address, po_type=self.po_type,
            approver_status_id=1, is_draft=True, is_wait_cp=True,
            due_receive_update=datetime.date(2026, 7, 20),
        )
        cancelled_po = PurchaseOrder.objects.create(
            cp=self.cp, vat_type=self.vat_type, ref_no='PO-SETTLE-3', distributor=self.distributor,
            credit=self.credit, branch_company=self.branch, address_company=self.address, po_type=self.po_type,
            approver_status_id=1, is_draft=True, is_wait_cp=True, is_cancel=True,
            due_receive_update=datetime.date(2026, 7, 20),
        )
        self._decide(self.approver)
        other_po.refresh_from_db()
        cancelled_po.refresh_from_db()
        self.assertTrue(other_po.is_wait_cp)
        self.assertTrue(cancelled_po.is_wait_cp)
        self.assertEqual(self.po.approver_status_id, 2)


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class PullFromCPTestCase(TestCase):
    """pullPOFromComparisonPrice: ดึงข้อมูลร้านที่เลือกจากใบเปรียบเทียบมาแทนที่ในใบสั่งซื้อฉบับแก้ไข"""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='pull_cp_user', password='password')
        self.cp_approver = User.objects.create_user(username='pull_cp_appr', password='password')
        self.special_approver = User.objects.create_user(username='pull_cp_special', password='password')
        self.client.login(username='pull_cp_user', password='password')
        session = self.client.session
        session['company_code'] = 'HO'
        session.save()

        self.branch = BaseBranchCompany.objects.create(id="1", code="HO", name="Head Office")
        self.vat_type = BaseVatType.objects.create(id="1", name="Vat 7%")
        self.address = BaseAddress.objects.create(name_th="Test Company", address="123 Test St")
        self.address2 = BaseAddress.objects.create(name_th="Other Company", address="456 Other St")
        BranchCompanyBaseAdress.objects.create(branch_company=self.branch, address=self.address)
        self.credit = BaseCredit.objects.create(name="Cash")
        self.credit2 = BaseCredit.objects.create(name="30 days")
        self.distributor = Distributor.objects.create(
            id="dist_pull_1", name="Old Distributor", credit=self.credit, vat_type=self.vat_type,
        )
        self.distributor2 = Distributor.objects.create(
            id="dist_pull_2", name="New Distributor", credit=self.credit2, vat_type=self.vat_type,
        )
        self.po_type = BasePOType.objects.create(id="po_type_pull", name="Standard PO")
        self.unit = BaseUnit.objects.create(name="ชิ้น")
        self.delivery = BaseDelivery.objects.create(name="คลังสินค้า")
        for i, name in ((1, "รอดำเนินการ"), (2, "อนุมัติ"), (3, "ไม่อนุมัติ"), (4, "ไม่ต้องอนุมัติ")):
            BaseApproveStatus.objects.create(id=i, name=name)

        self.requisit = Requisition.objects.create(
            purchase_requisition_id=1, pr_ref_no="PR-PULL-001", name=self.user,
            chief_approve_user_name=self.user, supplies_approve_user_name=self.user, branch_company=self.branch,
        )
        PurchaseRequisition.objects.create(requisition=self.requisit, branch_company=self.branch)
        self.req_item = RequisitionItem.objects.create(
            requisition_id=1, requisit=self.requisit, product_name='Item 1', quantity=5, quantity_pr=5,
        )
        self.req_item2 = RequisitionItem.objects.create(
            requisition_id=2, requisit=self.requisit, product_name='Item 2', quantity=3, quantity_pr=3,
        )
        self.cp = ComparisonPrice.objects.create(
            organizer=self.user, branch_company=self.branch, address_company=self.address,
            select_bidder=self.distributor, approver_user=self.cp_approver, ref_no='CP-PULL-1',
            examiner_status_id=2, approver_status_id=2, is_draft=False, approver_update=timezone.now(),
        )
        self.cpd = ComparisonPriceDistributor.objects.create(
            cp=self.cp, distributor=self.distributor, credit=self.credit, vat_type=self.vat_type,
            total_price=Decimal('100.00'), discount='0', total_after_discount=Decimal('100.00'),
            vat=Decimal('7.00'), amount=Decimal('107.00'), freight=Decimal('0.00'), is_select=True,
        )
        ComparisonPriceItem.objects.create(
            cp=self.cp.id, bidder=self.cpd, item=self.req_item, quantity=Decimal('5'), unit=self.unit,
            unit_price=Decimal('20'), discount='0', price=Decimal('100.00'),
        )
        self.po = PurchaseOrder.objects.create(
            cp=self.cp, vat_type=self.vat_type, ref_no='PO-PULL-1', distributor=self.distributor,
            credit=self.credit, stockman_user=self.user, approver_user=self.user, branch_company=self.branch,
            address_company=self.address, po_type=self.po_type, approver_status_id=1, is_draft=True,
            due_receive_update=datetime.date(2026, 7, 20), note='หมายเหตุเดิม', shipping='EMS',
            delivery=self.delivery,
        )
        copy_cp_price_and_items_to_po(self.po, self.cp)
        self.po.is_re_approve = True
        self.po.re_approve_requested_at = timezone.now() - datetime.timedelta(hours=1)
        self.po.save()
        #ใบเปรียบเทียบเปลี่ยนไปหลังใบสั่งซื้อคัดลอกไปแล้ว: เปลี่ยนร้านเป็นร้านใหม่ ราคาและรายการต่างจากเดิม
        self.cp.select_bidder = self.distributor2
        self.cp.address_company = self.address2
        self.cp.save()
        self.cpd2 = ComparisonPriceDistributor.objects.create(
            cp=self.cp, distributor=self.distributor2, credit=self.credit2, vat_type=self.vat_type,
            total_price=Decimal('300.00'), discount='0', total_after_discount=Decimal('300.00'),
            vat=Decimal('21.00'), amount=Decimal('321.00'), freight=Decimal('0.00'), is_select=True,
        )
        ComparisonPriceItem.objects.create(
            cp=self.cp.id, bidder=self.cpd2, item=self.req_item, quantity=Decimal('5'), unit=self.unit,
            unit_price=Decimal('40'), discount='0', price=Decimal('200.00'),
        )
        ComparisonPriceItem.objects.create(
            cp=self.cp.id, bidder=self.cpd2, item=self.req_item2, quantity=Decimal('2'), unit=self.unit,
            unit_price=Decimal('50'), discount='0', price=Decimal('100.00'),
        )

    def _url(self, po=None):
        return reverse('pullPOFromComparisonPrice', kwargs={'po_id': (po or self.po).id})

    def _edit_url(self):
        return reverse('editPOItem', kwargs={'po_id': self.po.id, 'isFromPR': 'False', 'isReApprove': 'True'})

    def _snapshot(self):
        self.po.refresh_from_db()
        return (
            self.po.distributor_id, self.po.credit_id, self.po.amount, self.po.approver_user_id,
            sorted(PurchaseOrderItem.objects.filter(po=self.po).values_list('id', flat=True)),
        )

    def test_pull_copies_cp_data(self):
        response = self.client.post(self._url())
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, self._edit_url())
        self.po.refresh_from_db()
        self.assertEqual(self.po.distributor, self.distributor2)
        self.assertEqual(self.po.credit, self.credit2)
        self.assertEqual(self.po.vat_type, self.vat_type)
        self.assertEqual(self.po.address_company, self.address2)
        self.assertEqual(self.po.approver_user, self.cp_approver)
        self.assertEqual(self.po.total_price, Decimal('300.00'))
        self.assertEqual(self.po.vat, Decimal('21.00'))
        self.assertEqual(self.po.amount, Decimal('321.00'))
        #ไม่ซ้อนรายการเดิม: จำนวนแถว = แถวของใบเปรียบเทียบ
        self.assertEqual(PurchaseOrderItem.objects.filter(po=self.po).count(), 2)
        self.assertTrue(po_matches_cp(self.po, self.cp))
        self.assertIn('ดึงข้อมูลจากใบเปรียบเทียบราคา CP-PULL-1 แล้ว ใบสั่งซื้อกลับเป็นแบบร่าง กรุณาตรวจสอบและกดบันทึกและส่งอนุมัติอีกครั้ง',
                      [str(m) for m in get_messages(response.wsgi_request)])

    def test_pull_keeps_po_only_fields(self):
        self.client.post(self._url())
        self.po.refresh_from_db()
        self.assertEqual(self.po.due_receive_update, datetime.date(2026, 7, 20))
        self.assertEqual(self.po.po_type, self.po_type)
        self.assertEqual(self.po.delivery, self.delivery)
        self.assertEqual(self.po.note, 'หมายเหตุเดิม')
        self.assertEqual(self.po.shipping, 'EMS')
        self.assertEqual(self.po.approver_status_id, 1)
        self.assertTrue(self.po.is_re_approve)
        self.assertTrue(self.po.is_draft)
        self.assertIsNotNone(self.po.re_approve_requested_at)

    def test_pull_on_submitted_po_returns_to_draft(self):
        self.po.is_draft = False
        self.po.save()
        queue = lambda: PurchaseOrder.objects.filter(
            approver_status_id=1, amount__gt=0, is_draft=False, approver_user=self.cp_approver, id=self.po.id)
        self.po.approver_user = self.cp_approver
        self.po.save()
        self.assertTrue(queue().exists())
        self.client.post(self._url())
        self.po.refresh_from_db()
        self.assertTrue(self.po.is_draft)
        self.assertEqual(self.po.approver_status_id, 1)
        self.assertFalse(queue().exists())

    def test_pull_clears_waiting_state(self):
        self.po.is_wait_cp = True
        self.po.auto_approved_by_cp = True
        self.po.save()
        self.client.post(self._url())
        self.po.refresh_from_db()
        self.assertFalse(self.po.is_wait_cp)
        self.assertFalse(self.po.auto_approved_by_cp)

    def test_pull_while_cp_pending_allowed(self):
        self.cp.approver_status_id = 1
        self.cp.save()
        response = self.client.post(self._url())
        self.assertEqual(response.status_code, 302)
        self.po.refresh_from_db()
        self.assertEqual(self.po.amount, Decimal('321.00'))
        self.assertEqual(self.po.distributor, self.distributor2)

    def test_pull_special_cp_uses_special_approver(self):
        self.cp.is_special_approve_cm = True
        self.cp.special_approver_user = self.special_approver
        self.cp.save()
        self.client.post(self._url())
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_user, self.special_approver)

    def test_pull_special_cp_without_special_approver_keeps_approver(self):
        self.cp.is_special_approve_cm = True
        self.cp.special_approver_user = None
        self.cp.save()
        self.client.post(self._url())
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_user, self.user)
        self.assertEqual(self.po.amount, Decimal('321.00'))

    def test_get_not_allowed(self):
        before = self._snapshot()
        self.assertEqual(self.client.get(self._url()).status_code, 405)
        self.assertEqual(self._snapshot(), before)

    def test_not_owner(self):
        User.objects.create_user(username='pull_cp_other', password='password')
        self.client.login(username='pull_cp_other', password='password')
        session = self.client.session
        session['company_code'] = 'HO'
        session.save()
        before = self._snapshot()
        self.assertEqual(self.client.post(self._url()).status_code, 403)
        self.assertEqual(self._snapshot(), before)

    def test_not_re_approve(self):
        self.po.is_re_approve = False
        self.po.save()
        before = self._snapshot()
        self.assertEqual(self.client.post(self._url()).status_code, 403)
        self.assertEqual(self._snapshot(), before)

    def test_po_not_from_cp(self):
        self.po.cp = None
        self.po.save()
        before = self._snapshot()
        self.assertEqual(self.client.post(self._url()).status_code, 403)
        self.assertEqual(self._snapshot(), before)

    def test_cp_cancelled(self):
        self.cp.is_cancel = True
        self.cp.save()
        before = self._snapshot()
        self.assertEqual(self.client.post(self._url()).status_code, 403)
        self.assertEqual(self._snapshot(), before)

    def test_cp_without_selected_bidder(self):
        self.cp.select_bidder = None
        self.cp.save()
        before = self._snapshot()
        response = self.client.post(self._url())
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, self._edit_url())
        self.assertIn('ไม่สามารถดึงข้อมูลจากใบเปรียบเทียบราคาได้ เนื่องจากใบเปรียบเทียบราคา CP-PULL-1 ยังไม่ได้เลือกผู้จำหน่าย',
                      [str(m) for m in get_messages(response.wsgi_request)])
        self.assertEqual(self._snapshot(), before)

    def test_pull_button_shown_only_on_re_approve(self):
        response = self.client.get(self._edit_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self._url())
        self.po.is_re_approve = False
        self.po.save()
        response = self.client.get(self._edit_url())
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, self._url())


    def _receive_goods(self):
        receive = Receive.objects.create(
            po=self.po, vat_type=self.vat_type, created=datetime.date(2026, 7, 21), branch_company=self.branch,
        )
        return ReceiveItem.objects.create(
            item=PurchaseOrderItem.objects.filter(po=self.po).first(), quantity=5, unit=self.unit, rc=receive,
        )

    def test_pull_refused_when_goods_received(self):
        receive_item = self._receive_goods()
        before = self._snapshot()
        response = self.client.post(self._url())
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, self._edit_url())
        self.assertIn('ไม่สามารถดึงข้อมูลจากใบเปรียบเทียบราคาได้ เนื่องจากใบสั่งซื้อ PO-PULL-1 มีการรับสินค้าแล้ว',
                      [str(m) for m in get_messages(response.wsgi_request)])
        #ไม่มีอะไรเปลี่ยน: หัวใบ รายการ (id เดิม) และใบรับสินค้ายังอยู่
        self.assertEqual(self._snapshot(), before)
        self.assertTrue(ReceiveItem.objects.filter(pk=receive_item.pk).exists())

    def test_pull_button_hidden_when_goods_received(self):
        self._receive_goods()
        response = self.client.get(self._edit_url())
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, self._url())


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class CancelWarningAndBadgeTestCase(TestCase):
    """เตือนใบสั่งซื้อที่ยังใช้งานตอนยกเลิกใบเปรียบเทียบ และ badge รอใบเปรียบเทียบอนุมัติ"""

    def setUp(self):
        #ใช้ fixture ชุดเดียวกับ SettleWaitingTestCase (cp, po ที่ is_wait_cp)
        SettleWaitingTestCase.setUp(self)
        self.client = self._client(self.organizer)

    _client = SettleWaitingTestCase._client

    def test_cancel_cp_modal_lists_active_po(self):
        response = self.client.get(reverse('showComparePricePO', args=(self.cp.id, 1)))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'ใบเปรียบเทียบนี้มีใบสั่งซื้อที่ยังใช้งานอยู่: PO-SETTLE-1')
        self.assertContains(response, 'กรุณายกเลิกใบสั่งซื้อเองหากไม่ใช้แล้ว')

    def test_cancel_cp_modal_no_warning_without_active_po(self):
        self.po.is_cancel = True
        self.po.save()
        response = self.client.get(reverse('showComparePricePO', args=(self.cp.id, 1)))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'ใบเปรียบเทียบนี้มีใบสั่งซื้อที่ยังใช้งานอยู่')

    def test_view_po_shows_wait_badge(self):
        response = self.client.get(reverse('viewPO'), {'tab': 'draft'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'PO-SETTLE-1')
        self.assertContains(response, 'รอใบเปรียบเทียบอนุมัติ')

    def test_view_po_no_badge_when_not_waiting(self):
        self.po.is_wait_cp = False
        self.po.save()
        response = self.client.get(reverse('viewPO'), {'tab': 'draft'})
        self.assertContains(response, 'PO-SETTLE-1')
        self.assertNotContains(response, 'รอใบเปรียบเทียบอนุมัติ')

    def test_show_po_shows_wait_badge(self):
        response = self.client.get(reverse('showPO', args=(self.po.id, 1)))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'รอใบเปรียบเทียบอนุมัติ')


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class ReviseOnlyCPScenarioTestCase(TestCase):
    """เคสจริง (เช่น S16911169 / CS16911054): ใบสั่งซื้ออนุมัติแล้ว กดขอเปลี่ยนแปลงรายละเอียด
    แล้วไปแก้เฉพาะใบเปรียบเทียบราคา (ราคาเปลี่ยน) ไม่ได้แก้ใบสั่งซื้อเอง ทำผ่าน view ทุกขั้นที่ทำได้"""

    def setUp(self):
        #ใช้ fixture ชุดเดียวกับ SubmitFollowCPTestCase (CP ร้านเดียว 5 x 20 = 107 รวมภาษี)
        SubmitFollowCPTestCase.setUp(self)
        purchasing, _ = Group.objects.get_or_create(name='จัดซื้อ')
        self.user.groups.add(purchasing)
        #หน้าอนุมัติใบเปรียบเทียบ (printCPApprove) ต้องมีสิทธิ CASCP ในระบบ
        BasePermission.objects.get_or_create(
            codename='CASCP', defaults={'name': 'special', 'ap_amount_min': Decimal('200000'), 'ap_amount_max': Decimal('99999999')},
        )
        #ผู้ตรวจสอบ = ผู้อนุมัติใบเปรียบเทียบคนเดียวกัน (printCPApprove ตั้งทั้งสองขั้นในครั้งเดียว)
        self.cp.examiner_user = self.cp_approver
        self.cp.approver_update = timezone.now() - datetime.timedelta(days=2)
        self.cp.save()
        #ใบสั่งซื้ออนุมัติแล้วก่อนเริ่มเคส
        self.po.approver_status_id = 2
        self.po.approver_update = timezone.now() - datetime.timedelta(days=2)
        self.po.is_draft = False
        self.po.save()

    _post_data = SubmitFollowCPTestCase._post_data
    _url = SubmitFollowCPTestCase._url

    def _client(self, user):
        client = Client()
        client.force_login(user)
        session = client.session
        session['company_code'] = 'HO'
        session.save()
        return client

    def _request_po_change(self):
        response = self.client.post(reverse('requestPOReApprove', args=(self.po.id,)))
        self.assertEqual(response.status_code, 302)
        self.po.refresh_from_db()
        self.assertTrue(self.po.is_draft)
        self.assertIsNotNone(self.po.re_approve_requested_at)

    def _revise_cp_prices_and_submit(self, change_price=True):
        """ขอเปลี่ยนแปลงใบเปรียบเทียบ แล้วแก้ราคาเป็น 5 x 30 = 160.50 (ถ้า change_price) และกดส่งอนุมัติ (ใบเปรียบเทียบรออนุมัติ)"""
        response = self.client.post(reverse('requestCPReApprove', args=(self.cp.id,)))
        self.assertEqual(response.status_code, 302)
        self.cp.refresh_from_db()
        self.assertEqual(self.cp.approver_status_id, 1)
        if not change_price:
            self.cp.is_draft = False
            self.cp.save()
            return
        ComparisonPriceDistributor.objects.filter(pk=self.cpd.pk).update(
            total_price=Decimal('150.00'), total_after_discount=Decimal('150.00'),
            vat=Decimal('10.50'), amount=Decimal('160.50'),
        )
        ComparisonPriceItem.objects.filter(bidder=self.cpd).update(unit_price=Decimal('30'), price=Decimal('150.00'))
        self.cp.is_draft = False
        self.cp.save()

    def _approve_cp(self):
        response = self._client(self.cp_approver).post(
            reverse('printCPApprove', args=(self.cp.id, 'False')), data={'status': 'อนุมัติ'})
        self.assertEqual(response.status_code, 302)
        self.cp.refresh_from_db()
        self.assertTrue(cp_fully_approved(self.cp))
        self.po.refresh_from_db()

    def _new_price_data(self):
        self.item = PurchaseOrderItem.objects.get(po=self.po)
        return self._post_data(unit_price='30.0000', price='150.00', total='150.00', vat='10.50', amount='160.50')

    def _pull(self):
        response = self.client.post(reverse('pullPOFromComparisonPrice', args=(self.po.id,)))
        self.assertEqual(response.status_code, 302)
        self.po.refresh_from_db()
        self.assertEqual(self.po.amount, Decimal('160.50'))
        self.assertTrue(self.po.is_draft)

    def test_pending_cp_pull_wait_then_cp_approval_approves_po(self):
        self._request_po_change()
        self._revise_cp_prices_and_submit()

        #หน้าแก้ไขใบสั่งซื้อ: เตือนใบเปรียบเทียบยังไม่อนุมัติ + ราคาไม่ตรง + มีปุ่มดึงข้อมูล
        response = self.client.get(self._url())
        self.assertTrue(response.context['cpNotApproved'])
        self.assertTrue(response.context['cpMismatch'])
        self.assertTrue(response.context['canPullFromCP'])

        #ส่งอนุมัติโดยไม่ดึงข้อมูล (ราคาเดิม) -> ไม่ให้ส่ง ไม่มีอะไรเปลี่ยน
        self.client.post(self._url(), data=self._post_data())
        self.po.refresh_from_db()
        self.assertTrue(self.po.is_draft)
        self.assertFalse(self.po.is_wait_cp)
        self.assertEqual(self.po.amount, Decimal('107.00'))

        #ดึงข้อมูลจากใบเปรียบเทียบ แล้วส่งอนุมัติ -> รอใบเปรียบเทียบ (ผู้อนุมัติใบสั่งซื้อยังไม่เห็น)
        self._pull()
        self.client.post(self._url(), data=self._new_price_data())
        self.po.refresh_from_db()
        self.assertTrue(self.po.is_wait_cp)
        self.assertTrue(self.po.is_draft)
        self.assertEqual(self.po.approver_status_id, 1)

        #ใบเปรียบเทียบอนุมัติ -> ใบสั่งซื้ออนุมัติตามอัตโนมัติ ผู้อนุมัติ = ผู้อนุมัติใบเปรียบเทียบ
        self._approve_cp()
        self.assertEqual(self.po.approver_status_id, 2)
        self.assertTrue(self.po.auto_approved_by_cp)
        self.assertFalse(self.po.is_draft)
        self.assertFalse(self.po.is_wait_cp)
        self.assertEqual(self.po.approver_user, self.cp_approver)
        self.assertEqual(self.po.amount, Decimal('160.50'))

    def test_cp_approved_first_then_pull_and_submit_approves_po(self):
        self._request_po_change()
        self._revise_cp_prices_and_submit()
        self._approve_cp()
        #ใบสั่งซื้อยังเป็นแบบร่าง (ไม่ได้รอ) ไม่ถูกอนุมัติเอง
        self.assertEqual(self.po.approver_status_id, 1)
        self.assertTrue(self.po.is_draft)

        self._pull()
        self.client.post(self._url(), data=self._new_price_data())
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 2)
        self.assertTrue(self.po.auto_approved_by_cp)
        self.assertEqual(self.po.amount, Decimal('160.50'))

    def test_cp_approved_po_submitted_without_pull_goes_to_po_approver(self):
        self._request_po_change()
        self._revise_cp_prices_and_submit()
        self._approve_cp()
        response = self.client.get(self._url())
        self.assertTrue(response.context['cpMismatch'])

        #ไม่ดึงข้อมูล ส่งราคาเดิม -> ไม่อนุมัติเอง ส่งไปให้ผู้อนุมัติใบสั่งซื้อพิจารณา
        self.client.post(self._url(), data=self._post_data())
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 1)
        self.assertFalse(self.po.is_draft)
        self.assertFalse(self.po.auto_approved_by_cp)
        self.assertEqual(self.po.amount, Decimal('107.00'))

    def test_only_cp_revised_po_not_requested_keeps_old_approved_po(self):
        #ขอเปลี่ยนแปลงเฉพาะใบเปรียบเทียบ ไม่ได้กดขอเปลี่ยนแปลงใบสั่งซื้อ
        self._revise_cp_prices_and_submit()
        self._approve_cp()
        #ระบบไม่แตะใบสั่งซื้อที่อนุมัติแล้ว: ยังอนุมัติอยู่ด้วยราคาเดิม (ผู้จัดซื้อต้องขอเปลี่ยนแปลงใบสั่งซื้อเอง)
        self.assertEqual(self.po.approver_status_id, 2)
        self.assertEqual(self.po.amount, Decimal('107.00'))
        self.assertFalse(po_matches_cp(self.po, self.cp))

    def test_both_revised_price_unchanged_po_first_auto_approves(self):
        #ขอเปลี่ยนแปลงทั้งใบสั่งซื้อ (ก่อน) และใบเปรียบเทียบ ราคา/ผู้จำหน่ายไม่เปลี่ยน -> ใบเปรียบเทียบอนุมัติแล้ว ใบสั่งซื้ออนุมัติเอง
        self._request_po_change()
        self._revise_cp_prices_and_submit(change_price=False)
        self.client.post(self._url(), data=self._post_data())
        self.po.refresh_from_db()
        self.assertTrue(self.po.is_wait_cp)
        self._approve_cp()
        self.assertEqual(self.po.approver_status_id, 2)
        self.assertTrue(self.po.auto_approved_by_cp)

    def test_both_revised_price_unchanged_cp_approved_before_po_request(self):
        #ใบเปรียบเทียบขอเปลี่ยนแปลงและอนุมัติเสร็จก่อน แล้วจึงกดขอเปลี่ยนแปลงใบสั่งซื้อ
        #ใบเปรียบเทียบอนุมัติหลังการอนุมัติเดิมของใบสั่งซื้อ -> ใบสั่งซื้ออนุมัติเอง
        self._revise_cp_prices_and_submit(change_price=False)
        self._approve_cp()
        self._request_po_change()
        self.assertIsNotNone(self.po.re_approve_prev_decision_at)
        self.client.post(self._url(), data=self._post_data())
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 2)
        self.assertTrue(self.po.auto_approved_by_cp)
        self.assertEqual(self.po.approver_user, self.cp_approver)

    def test_po_rejected_after_cp_approval_resubmit_goes_to_po_approver(self):
        #กฎ B: ผู้อนุมัติใบสั่งซื้อปฏิเสธหลังใบเปรียบเทียบอนุมัติ แล้วผู้จัดซื้อขอเปลี่ยนแปลงและส่งใหม่โดยไม่แก้ใบเปรียบเทียบ
        #-> ไม่อนุมัติเอง ต้องกลับไปที่ผู้อนุมัติใบสั่งซื้อ
        PurchaseOrder.objects.filter(pk=self.po.pk).update(approver_status_id=1)
        approve_url = reverse('editPOApprove', kwargs={'po_id': self.po.id, 'isFromHome': 'False'})
        self.client.post(approve_url, data={'status': 'ไม่อนุมัติ', 'reject_reason': 'ที่อยู่ผิด'})
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 3)
        self._request_po_change()
        self.client.post(self._url(), data=self._post_data())
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 1)
        self.assertFalse(self.po.is_draft)
        self.assertFalse(self.po.auto_approved_by_cp)

    def test_po_rejected_then_cp_reapproved_resubmit_goes_to_po_approver(self):
        #ผู้อนุมัติใบสั่งซื้อปฏิเสธ แล้วขอเปลี่ยนแปลงใบเปรียบเทียบ (ไม่แก้ราคา) และอนุมัติใหม่หลังการปฏิเสธ
        #แล้วจึงขอเปลี่ยนแปลงใบสั่งซื้อและส่ง -> ไม่อนุมัติเอง (ไม่ใช้เวลาปฏิเสธเป็นเกณฑ์) ต้องกลับไปที่ผู้อนุมัติใบสั่งซื้อ
        PurchaseOrder.objects.filter(pk=self.po.pk).update(approver_status_id=1)
        approve_url = reverse('editPOApprove', kwargs={'po_id': self.po.id, 'isFromHome': 'False'})
        self.client.post(approve_url, data={'status': 'ไม่อนุมัติ', 'reject_reason': 'ที่อยู่ผิด'})
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 3)
        self._revise_cp_prices_and_submit(change_price=False)
        self._approve_cp()
        self._request_po_change()
        self.assertIsNone(self.po.re_approve_prev_decision_at)
        self.client.post(self._url(), data=self._post_data())
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 1)
        self.assertFalse(self.po.is_draft)
        self.assertFalse(self.po.auto_approved_by_cp)


    def _set_po_approver(self, user):
        PurchaseOrder.objects.filter(pk=self.po.pk).update(approver_user=user)
        self.po.refresh_from_db()

    def test_po_only_revision_matching_auto_approves(self):
        #ขอเปลี่ยนแปลงเฉพาะใบสั่งซื้อ (ใบเปรียบเทียบไม่ได้ขอเปลี่ยนแปลง) ร้านค้า ราคา รายการ ผู้อนุมัติตรงกับใบเปรียบเทียบ
        #-> อนุมัติอัตโนมัติทันทีตอนส่ง
        self._set_po_approver(self.cp_approver)
        self._request_po_change()
        self.assertIsNotNone(self.po.re_approve_prev_decision_at)
        response = self.client.post(self._url(), data=self._post_data())
        self.assertEqual(response.status_code, 302)
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 2)
        self.assertTrue(self.po.auto_approved_by_cp)
        self.assertFalse(self.po.is_draft)
        self.assertEqual(self.po.approver_user, self.cp_approver)

    def test_po_only_revision_approver_differs_goes_to_po_approver(self):
        #ผู้อนุมัติของใบสั่งซื้อไม่ตรงกับผู้อนุมัติใบเปรียบเทียบ -> ส่งให้ผู้อนุมัติใบสั่งซื้อ
        self.assertNotEqual(self.po.approver_user, self.cp_approver)
        self._request_po_change()
        self.client.post(self._url(), data=self._post_data())
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 1)
        self.assertFalse(self.po.is_draft)
        self.assertFalse(self.po.auto_approved_by_cp)

    def test_po_only_revision_pending_cp_still_waits(self):
        #ใบเปรียบเทียบถูกขอเปลี่ยนแปลงค้างอยู่ (ยังไม่อนุมัติ) -> ใบสั่งซื้อรอใบเปรียบเทียบ ไม่อนุมัติเอง
        self._set_po_approver(self.cp_approver)
        self._request_po_change()
        self._revise_cp_prices_and_submit(change_price=False)
        self.client.post(self._url(), data=self._post_data())
        self.po.refresh_from_db()
        self.assertTrue(self.po.is_wait_cp)
        self.assertEqual(self.po.approver_status_id, 1)

    def test_po_only_revision_rejected_po_goes_to_po_approver(self):
        #ใบที่ผู้อนุมัติใบสั่งซื้อปฏิเสธ แม้ทุกอย่างตรงกับใบเปรียบเทียบ ต้องกลับไปที่ผู้อนุมัติใบสั่งซื้อ
        self._set_po_approver(self.cp_approver)
        PurchaseOrder.objects.filter(pk=self.po.pk).update(approver_status_id=3, approver_update=timezone.now())
        self._request_po_change()
        self.assertIsNone(self.po.re_approve_prev_decision_at)
        self.client.post(self._url(), data=self._post_data())
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 1)
        self.assertFalse(self.po.auto_approved_by_cp)

    def test_po_only_revision_cancelled_po_goes_to_po_approver(self):
        #ใบที่ยกเลิกแล้วเปิดใช้ใหม่ ต้องให้ผู้อนุมัติใบสั่งซื้ออนุมัติ
        self._set_po_approver(self.cp_approver)
        PurchaseOrder.objects.filter(pk=self.po.pk).update(is_cancel=True, cancel_reason='ยกเลิก')
        self._request_po_change()
        self.assertIsNone(self.po.re_approve_prev_decision_at)
        self.client.post(self._url(), data=self._post_data())
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 1)
        self.assertFalse(self.po.auto_approved_by_cp)

    def test_pull_then_submit_keeps_quotation_file(self):
        #ดึงข้อมูลจากใบเปรียบเทียบได้ไฟล์ใบเสนอราคามา แล้วกดบันทึกและส่งอนุมัติ (ไม่ได้เลือกไฟล์ใหม่) ไฟล์ต้องไม่หาย
        ComparisonPriceDistributor.objects.filter(pk=self.cpd.pk).update(quotation_pdf='pdfs/quotation/CM/2026/11/03/q.jpg')
        self._request_po_change()
        self._revise_cp_prices_and_submit()
        self._pull()
        self.assertEqual(self.po.quotation_pdf.name, 'pdfs/quotation/CM/2026/11/03/q.jpg')
        self.client.post(self._url(), data=self._new_price_data())
        self.po.refresh_from_db()
        self.assertEqual(self.po.quotation_pdf.name, 'pdfs/quotation/CM/2026/11/03/q.jpg')

    def test_pull_refused_when_po_received_by_upload(self):
        #รับของผ่านการอัปโหลด/ซิงก์ (is_receive ไม่มีใบรับสินค้าในระบบ) -> ห้ามดึงข้อมูลทับ
        self._request_po_change()
        PurchaseOrder.objects.filter(pk=self.po.pk).update(is_receive=True, receive_update=datetime.date(2026, 11, 25))
        PurchaseOrderItem.objects.filter(po=self.po).update(is_receive=True)
        items_before = sorted(PurchaseOrderItem.objects.filter(po=self.po).values_list('id', flat=True))
        response = self.client.get(self._url())
        self.assertFalse(response.context['canPullFromCP'])
        self.client.post(reverse('pullPOFromComparisonPrice', args=(self.po.id,)))
        self.assertEqual(sorted(PurchaseOrderItem.objects.filter(po=self.po).values_list('id', flat=True)), items_before)
        self.assertTrue(PurchaseOrderItem.objects.filter(po=self.po, is_receive=True).exists())

    def test_po_only_revision_pull_changes_approver_auto_approves(self):
        #ใบสั่งซื้อเคยอนุมัติโดยคนอื่น ขอเปลี่ยนแปลงเฉพาะใบสั่งซื้อ แล้วกดดึงข้อมูลจนผู้อนุมัติตรงกับใบเปรียบเทียบ
        #-> อนุมัติเอง: ยึดการอนุมัติของใบเปรียบเทียบ (ร้านค้า ราคา รายการ ผู้อนุมัติ ตรงกับใบเปรียบเทียบที่อนุมัติแล้ว)
        self.assertNotEqual(self.po.approver_user, self.cp_approver)
        self._request_po_change()
        response = self.client.post(reverse('pullPOFromComparisonPrice', args=(self.po.id,)))
        self.assertEqual(response.status_code, 302)
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_user, self.cp_approver)
        self.assertIsNotNone(self.po.re_approve_prev_decision_at)
        self.item = PurchaseOrderItem.objects.get(po=self.po)
        self.client.post(self._url(), data=self._post_data())
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 2)
        self.assertTrue(self.po.auto_approved_by_cp)

@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class CancelledCPApproveQueueTestCase(TestCase):
    """ใบเปรียบเทียบที่ยกเลิกแล้ว (แม้สถานะยังรอดำเนินการ เช่นใบเก่าที่ขอเปลี่ยนแปลงค้างไว้) ไม่อยู่ในคิวอนุมัติ และอนุมัติไม่ได้"""

    def setUp(self):
        SettleWaitingTestCase.setUp(self)
        #viewCPApprove ต้องมี UserProfile (findCompanyIn)
        position = Position.objects.create(name='ผู้อนุมัติใบเปรียบเทียบ')
        for u in (self.approver, self.examiner):
            UserProfile.objects.create(user=u, position=position).branch_company.add(self.branch)

    _client = SettleWaitingTestCase._client

    def _cancel(self):
        ComparisonPrice.objects.filter(pk=self.cp.pk).update(is_cancel=True, is_re_approve=True)

    def test_cancelled_cp_hidden_from_view_cp_approve(self):
        client = self._client(self.approver)
        self.assertContains(client.get(reverse('viewCPApprove')), 'CP-SETTLE-1')
        self._cancel()
        self.assertNotContains(client.get(reverse('viewCPApprove')), 'CP-SETTLE-1')

    def test_cancelled_cp_not_approvable(self):
        client = self._client(self.approver)
        url = reverse('printCPApprove', args=(self.cp.id, 'False'))
        self.assertTrue(client.get(url).context['isApprover'])
        self._cancel()
        self.assertFalse(client.get(url).context['isApprover'])
        client.post(url, data={'status': 'อนุมัติ'})
        self.cp.refresh_from_db()
        self.assertEqual(self.cp.approver_status_id, 1)

    def test_cancelled_cp_examiner_not_examinable(self):
        ComparisonPrice.objects.filter(pk=self.cp.pk).update(examiner_status_id=1)
        client = self._client(self.examiner)
        url = reverse('printCPApprove', args=(self.cp.id, 'False'))
        self.assertTrue(client.get(url).context['isExaminer'])
        self._cancel()
        self.assertFalse(client.get(url).context['isExaminer'])


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class CPSendWithPOTestCase(TestCase):
    """หน้าแก้ใบเปรียบเทียบฉบับแก้ไข: ปุ่ม "บันทึกและส่งอนุมัติพร้อมแก้ใบสั่งซื้อ"
    ขอเปลี่ยนแปลงใบสั่งซื้อที่ผูกอยู่ + ดึงข้อมูลจากใบเปรียบเทียบ + รออนุมัติตามใบเปรียบเทียบ ให้อัตโนมัติ"""

    def setUp(self):
        ReviseOnlyCPScenarioTestCase.setUp(self)

    _post_data = SubmitFollowCPTestCase._post_data
    _url = SubmitFollowCPTestCase._url
    _client = ReviseOnlyCPScenarioTestCase._client
    _revise_cp_prices_and_submit = ReviseOnlyCPScenarioTestCase._revise_cp_prices_and_submit
    _approve_cp = ReviseOnlyCPScenarioTestCase._approve_cp

    def _cp_url(self):
        return reverse('printComparePricePO', args=(self.cp.id,))

    def _cp_post(self, button='btnSaveAndSendWithPO'):
        data = {
            'select_bidder': self.distributor.id,
            'address_company': self.address.id,
            'examiner_user': self.cp_approver.id,
            'approver_user': self.cp_approver.id,
            'amount_diff': '0.00',
            'note': '',
            button: '',
        }
        return self.client.post(self._cp_url(), data)

    def _revise_cp_draft(self):
        """ขอเปลี่ยนแปลงใบเปรียบเทียบ แล้วแก้ราคาเป็น 5 x 30 = 160.50 (ยังเป็นแบบร่าง ยังไม่กดส่ง)"""
        response = self.client.post(reverse('requestCPReApprove', args=(self.cp.id,)))
        self.assertEqual(response.status_code, 302)
        ComparisonPriceDistributor.objects.filter(pk=self.cpd.pk).update(
            total_price=Decimal('150.00'), total_after_discount=Decimal('150.00'),
            vat=Decimal('10.50'), amount=Decimal('160.50'),
        )
        ComparisonPriceItem.objects.filter(bidder=self.cpd).update(unit_price=Decimal('30'), price=Decimal('150.00'))

    def test_button_shown_for_revised_cp_with_linked_po(self):
        self._revise_cp_draft()
        response = self.client.get(self._cp_url())
        self.assertTrue(response.context['canSendWithPO'])
        self.assertContains(response, 'บันทึกและส่งอนุมัติพร้อมแก้ใบสั่งซื้อ')

    def test_send_with_po_revises_pulls_and_opens_po_edit(self):
        self._revise_cp_draft()
        response = self._cp_post()
        #ไปหน้าแก้ไขใบสั่งซื้อ (ฉบับแก้ไข) ให้ตรวจ/แก้ก่อนส่งอนุมัติ
        self.assertRedirects(response, self._url(), fetch_redirect_response=False)
        self.cp.refresh_from_db()
        self.assertFalse(self.cp.is_draft)
        self.po.refresh_from_db()
        #ใบสั่งซื้อ: ฉบับแก้ไข ดึงราคาใหม่มาแล้ว เป็นแบบร่าง ยังไม่ส่งอนุมัติ
        self.assertTrue(self.po.is_re_approve)
        self.assertIsNotNone(self.po.re_approve_requested_at)
        self.assertEqual(self.po.amount, Decimal('160.50'))
        self.assertTrue(self.po.is_draft)
        self.assertFalse(self.po.is_wait_cp)
        self.assertEqual(self.po.approver_status_id, 1)
        #กดบันทึกและส่งอนุมัติในหน้าแก้ไขใบสั่งซื้อ -> รอใบเปรียบเทียบ
        self.item = PurchaseOrderItem.objects.get(po=self.po)
        self.client.post(self._url(), data=self._post_data(
            unit_price='30.0000', price='150.00', total='150.00', vat='10.50', amount='160.50'))
        self.po.refresh_from_db()
        self.assertTrue(self.po.is_wait_cp)
        #ใบเปรียบเทียบอนุมัติ -> ใบสั่งซื้ออนุมัติตามเอง
        self._approve_cp()
        self.assertEqual(self.po.approver_status_id, 2)
        self.assertTrue(self.po.auto_approved_by_cp)
        self.assertEqual(self.po.approver_user, self.cp_approver)

    def test_plain_send_does_not_touch_po(self):
        self._revise_cp_draft()
        self._cp_post(button='btnSaveAndSend')
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 2)
        self.assertFalse(self.po.is_re_approve)
        self.assertEqual(self.po.amount, Decimal('107.00'))

    def test_received_po_skipped_with_warning(self):
        PurchaseOrder.objects.filter(pk=self.po.pk).update(is_receive=True, receive_update=datetime.date(2026, 11, 25))
        self._revise_cp_draft()
        response = self.client.get(self._cp_url())
        self.assertFalse(response.context['canSendWithPO'])
        self.assertContains(response, 'รับสินค้าแล้ว')
        response = self._cp_post()
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 2)
        self.assertEqual(self.po.amount, Decimal('107.00'))
        self.assertFalse(self.po.is_re_approve)

    def test_po_of_other_purchaser_skipped(self):
        other = User.objects.create_user(username='other_purchaser', password='password')
        PurchaseOrder.objects.filter(pk=self.po.pk).update(stockman_user=other)
        self._revise_cp_draft()
        response = self.client.get(self._cp_url())
        self.assertFalse(response.context['canSendWithPO'])
        self._cp_post()
        self.po.refresh_from_db()
        self.assertEqual(self.po.approver_status_id, 2)
        self.assertEqual(self.po.amount, Decimal('107.00'))
