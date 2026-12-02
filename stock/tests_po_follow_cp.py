from decimal import Decimal

from django.contrib.auth.models import User
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from stock.models import (
    BaseAddress,
    BaseApproveStatus,
    BaseBranchCompany,
    BaseCredit,
    BasePermission,
    BasePOType,
    BaseVatType,
    BranchCompanyBaseAdress,
    ComparisonPrice,
    ComparisonPriceDistributor,
    Distributor,
    Position,
    PositionBasePermission,
    PurchaseOrder,
    UserProfile,
)
from stock.po_follow_cp import backfill_special_and_po_approver, sole_special_approver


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
