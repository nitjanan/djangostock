import datetime
import json
from decimal import Decimal
from unittest import mock

import requests

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework.test import APIClient

from stock.models import (
    BaseAddress,
    BaseApproveStatus,
    BaseBranchCompany,
    BaseCar,
    BaseUnit,
    BaseVatType,
    BranchCompanyBaseAdress,
    Category,
    MarketOilPriceDaily,
    MarketOilPriceMonthly,
    PoSpendType,
    PoSpendTypeCategory,
    PoSpendTypePrefix,
    Product,
    PurchaseOrder,
    PurchaseOrderItem,
    Requisition,
    RequisitionItem,
)
from stock.oil_price import OilPriceError, ensure_today_price, parse_today_price, recompute_month
from stock.po_spend_summary import band_index, collect_po_spend_summary

START, END = "2026-01-01", "2026-12-31"


def bangchak_payload(oils):
    return [{"OilList": json.dumps([{"OilName": n, "PriceToday": p} for n, p in oils])}]


def clear_seeded_oil_prices():
    """migration 0167 ใส่ราคาย้อนหลังปี 2026 ไว้ เทสต์ราคาน้ำมันเริ่มจากตารางว่าง (rollback หลังจบแต่ละเทสต์)"""
    MarketOilPriceDaily.objects.all().delete()
    MarketOilPriceMonthly.objects.all().delete()


@override_settings(MARKET_OIL_AUTO_FETCH=False)
class PoSpendSummaryTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.s1 = BaseBranchCompany.objects.create(id="1", code="S1", name="ศิลาชัย")
        cls.r1 = BaseBranchCompany.objects.create(id="2", code="R1", name="ครีเอทีฟ มิเนอรัล")
        cls.vat = BaseVatType.objects.create(id="1", name="Vat 7%")
        cls.address = BaseAddress.objects.create(name_th="Test Co", address="1 Test Rd")
        BranchCompanyBaseAdress.objects.create(branch_company=cls.s1, address=cls.address)
        for i, name in [(1, "รออนุมัติ"), (2, "อนุมัติ"), (3, "ไม่อนุมัติ")]:
            BaseApproveStatus.objects.create(id=i, name=name)
        cls.user = User.objects.create_user(username="po_spend", password="x")
        cls.litre = BaseUnit.objects.create(name="ลิตร")
        cls.piece = BaseUnit.objects.create(name="ชิ้น")

        # migration 0162 สร้างประเภทตั้งต้นไว้แล้ว
        cls.fuel = PoSpendType.objects.get(code="fuel")
        cls.parts = PoSpendType.objects.get(code="parts")
        cls.oil_cat = Category.objects.create(name="หมวดน้ำมัน", slug="oil")
        cls.parts_cat = Category.objects.create(name="หมวดอะไหล่", slug="parts")
        cls.other_cat = Category.objects.create(name="หมวดใหม่", slug="new")
        PoSpendTypeCategory.objects.create(category=cls.oil_cat, spend_type=cls.fuel)
        PoSpendTypeCategory.objects.create(category=cls.parts_cat, spend_type=cls.parts)
        cls.diesel = Product.objects.create(id="OL-1", name="ดีเซล B7", slug="ol-1", category=cls.oil_cat)
        cls.filter = Product.objects.create(id="HA-1", name="ไส้กรอง", slug="ha-1", category=cls.parts_cat)
        cls.pump = Product.objects.create(id="HA-2", name="ปั๊มน้ำ", slug="ha-2", category=cls.parts_cat)
        cls.glove = Product.objects.create(id="NW-1", name="ถุงมือ", slug="nw-1", category=cls.other_cat)
        cls.car = BaseCar.objects.create(code="S20", name="รถจีน9")
        cls.requisit = Requisition.objects.create(
            name=cls.user, chief_approve_user_name=cls.user, supplies_approve_user_name=cls.user,
            branch_company=cls.s1, car=cls.car,
        )

    def po(self, ref, company, day, amount, status=2, cancel=False):
        return PurchaseOrder.objects.create(
            vat_type=self.vat, ref_no=ref, stockman_user=self.user, approver_user=self.user,
            branch_company=company, address_company=self.address, approver_status_id=status,
            is_cancel=cancel, created=day, amount=Decimal(amount),
        )

    def line(self, po, product, price, quantity="1", unit=None, requisit=None):
        item = RequisitionItem.objects.create(requisition_id=1, product=product, requisit=requisit)
        return PurchaseOrderItem.objects.create(
            po=po, item=item, price=Decimal(price), quantity=Decimal(quantity), unit=unit or self.piece,
        )

    def cell(self, result, code, company, month):
        category = next(c for c in result["paycategory"] if c["code"] == code)
        return next(d for d in category["data"] if d["company"] == company and d["month"] == month)

    def test_line_amount_spreads_po_total_including_vat(self):
        po = self.po("PO-1", self.s1, datetime.date(2026, 1, 10), "1070.00")
        self.line(po, self.filter, "600.00", requisit=self.requisit)
        self.line(po, self.pump, "400.00")

        result = collect_po_spend_summary(START, END)

        parts = self.cell(result, "parts", "S1", "2026-01")
        self.assertEqual(parts["amount"], 1070.0)
        self.assertEqual(parts["lines"], 2)
        self.assertEqual(parts["largest"], {"product": "ไส้กรอง", "amount": 642.0})
        self.assertEqual(result["machines"], [{"company": "S1", "month": "2026-01", "count": 1}])

    def test_oil_po_counts_litres_and_bands(self):
        oil = self.po("PO-OIL", self.s1, datetime.date(2026, 2, 3), "160500.00")
        self.line(oil, self.diesel, "150000.00", quantity="5000", unit=self.litre)
        small = self.po("PO-NON", self.s1, datetime.date(2026, 2, 5), "10000.00")
        self.line(small, self.filter, "10000.00")
        self.po("PO-NON2", self.r1, datetime.date(2026, 2, 6), "10000.01").purchaseorderitem_set.create(
            item=RequisitionItem.objects.create(requisition_id=1, product=self.pump), price=Decimal("10000.01"),
        )

        result = collect_po_spend_summary(START, END)

        fuel = self.cell(result, "fuel", "S1", "2026-02")
        self.assertEqual((fuel["amount"], fuel["litres"]), (160500.0, 5000.0))
        self.assertEqual(
            result["po_count"],
            [
                {"company": "R1", "month": "2026-02", "oil": 0, "non_oil": 1},
                {"company": "S1", "month": "2026-02", "oil": 1, "non_oil": 1},
            ],
        )
        bands = {(b["company"], b["oil"], b["band"]): b["count"] for b in result["amount_band"]}
        self.assertEqual(bands, {("R1", False, 1): 1, ("S1", False, 0): 1, ("S1", True, 10): 1})
        self.assertEqual([c["code"] for c in result["companies"]], ["R1", "S1"])

    def test_unmapped_category_kept_so_totals_match_export(self):
        po = self.po("PO-2", self.s1, datetime.date(2026, 3, 1), "500.00")
        self.line(po, self.glove, "500.00")

        result = collect_po_spend_summary(START, END)

        self.assertEqual(self.cell(result, "unmapped", "S1", "2026-03")["amount"], 500.0)
        self.assertEqual(result["unmapped_categories"], [{"name": "หมวดใหม่", "amount": 500.0, "lines": 1}])

    def test_skips_unapproved_cancelled_and_out_of_range(self):
        for ref, kwargs in [
            ("PO-W", dict(status=1)),
            ("PO-C", dict(cancel=True)),
        ]:
            self.line(self.po(ref, self.s1, datetime.date(2026, 4, 1), "100", **kwargs), self.filter, "100")
        self.line(self.po("PO-OLD", self.s1, datetime.date(2025, 12, 31), "100"), self.filter, "100")

        result = collect_po_spend_summary(START, END)

        self.assertEqual(result["po_count"], [])
        self.assertTrue(all(not c["data"] for c in result["paycategory"]))

    def test_band_edges_include_upper_limit(self):
        self.assertEqual(band_index(Decimal("0")), 0)
        self.assertEqual(band_index(Decimal("10000")), 0)
        self.assertEqual(band_index(Decimal("10000.01")), 1)
        self.assertEqual(band_index(Decimal("100000")), 9)
        self.assertEqual(band_index(Decimal("100000.01")), 10)

    def test_api_requires_login_and_returns_summary(self):
        url = reverse("getapiPoSpendSummaryAll", args=[START, END])
        client = APIClient()
        self.assertEqual(client.get(url).status_code, 401)

        client.force_authenticate(self.user)
        response = client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertIn("paycategory", response.json())

        bad = client.get(reverse("getapiPoSpendSummaryAll", args=["2026-13-01", END]))
        self.assertEqual(bad.status_code, 400)


class MarketOilPriceTestCase(TestCase):
    def setUp(self):
        clear_seeded_oil_prices()

    def test_parse_today_price_by_product_name(self):
        payload = bangchak_payload([("ดีเซล B20", 32.9), ("ไฮดีเซล S", 39.34)])
        self.assertEqual(parse_today_price(payload, "ไฮดีเซล S"), Decimal("39.34"))
        with self.assertRaises(OilPriceError):
            parse_today_price(payload, "ไม่มี")
        with self.assertRaises(OilPriceError):
            parse_today_price({"unexpected": True}, "ไฮดีเซล S")

    def test_month_average_and_manual_month_is_kept(self):
        for day, price in [(1, "39.00"), (2, "40.00"), (3, "41.50")]:
            MarketOilPriceDaily.objects.create(date=datetime.date(2026, 11, day), product_name="x", price=price)
        month = recompute_month(datetime.date(2026, 11, 3))
        self.assertEqual((month.price, month.days, month.is_manual), (Decimal("40.17"), 3, False))

        MarketOilPriceMonthly.objects.filter(pk=month.pk).update(price=Decimal("38.00"), is_manual=True)
        MarketOilPriceDaily.objects.create(date=datetime.date(2026, 11, 4), product_name="x", price="50.00")
        recompute_month(datetime.date(2026, 11, 4))
        self.assertEqual(MarketOilPriceMonthly.objects.get(pk=month.pk).price, Decimal("38.00"))

    def test_command_saves_today_and_monthly_average(self):
        response = mock.Mock()
        response.json.return_value = bangchak_payload([("ไฮดีเซล S", 39.34)])
        with mock.patch("stock.oil_price.requests.get", return_value=response):
            call_command("fetch_oil_price", stdout=mock.Mock())

        self.assertEqual(MarketOilPriceDaily.objects.get().price, Decimal("39.34"))
        self.assertEqual(MarketOilPriceMonthly.objects.get().days, 1)


    def test_ensure_today_price_fetches_once_and_survives_errors(self):
        from django.core.cache import cache

        cache.clear()
        response = mock.Mock()
        response.json.return_value = bangchak_payload([("ไฮดีเซล S", 39.34)])
        morning = datetime.datetime.now().replace(hour=6, minute=0)
        with mock.patch("stock.oil_price.requests.get", return_value=response) as get:
            ensure_today_price(now=morning)
            ensure_today_price(now=morning)  # มีราคาวันนี้แล้ว ไม่ยิงซ้ำ
        self.assertEqual(get.call_count, 1)
        self.assertEqual(MarketOilPriceDaily.objects.get().price, Decimal("39.34"))

        MarketOilPriceDaily.objects.all().delete()
        cache.clear()
        with mock.patch("stock.oil_price.requests.get", side_effect=requests.ConnectionError) as get:
            self.assertIsNone(ensure_today_price(now=morning))  # ดึงไม่ได้ไม่ทำให้พัง
            ensure_today_price(now=morning)  # เพิ่งลองไป ยังไม่ลองซ้ำ
        self.assertEqual(get.call_count, 1)

    def test_ensure_today_price_waits_until_price_takes_effect(self):
        early = datetime.datetime.now().replace(hour=4, minute=30)
        with mock.patch("stock.oil_price.requests.get") as get:
            ensure_today_price(now=early)
        get.assert_not_called()

    @override_settings(MARKET_OIL_AUTO_FETCH=False)
    def test_ensure_today_price_can_be_turned_off(self):
        with mock.patch("stock.oil_price.requests.get") as get:
            ensure_today_price(now=datetime.datetime.now().replace(hour=9))
        get.assert_not_called()

class PoSpendSummaryHtmlRulesTestCase(PoSpendSummaryTestCase):
    """กติกาเดียวกับหน้าต้นแบบ Mine PO Spend Dashboard (IT)"""

    def test_non_mine_company_j1_is_left_out(self):
        j1 = BaseBranchCompany.objects.create(id="10", code="J1", name="เจ.โอ.บี")
        self.line(self.po("PO-J1", j1, datetime.date(2026, 5, 1), "1000"), self.filter, "1000")
        self.line(self.po("PO-S1", self.s1, datetime.date(2026, 5, 1), "500"), self.filter, "500")

        result = collect_po_spend_summary(START, END)

        self.assertEqual([c["code"] for c in result["companies"]], ["S1"])
        self.assertEqual([r["company"] for r in result["po_count"]], ["S1"])

    def test_item_without_category_uses_code_prefix(self):
        machine = Product.objects.create(id="PT-0001", name="รถตักมือสอง", slug="pt-0001")
        unknown = Product.objects.create(id="ZZ-0001", name="ของแปลก", slug="zz-0001")
        # migration 0165 ตั้ง PT → เครื่องจักร ไว้แล้ว
        self.assertEqual(PoSpendTypePrefix.objects.get(prefix="PT").spend_type.code, "capex")
        po = self.po("PO-PT", self.s1, datetime.date(2026, 3, 1), "3000")
        self.line(po, machine, "2000")
        self.line(po, unknown, "1000")

        result = collect_po_spend_summary(START, END)

        self.assertEqual(self.cell(result, "capex", "S1", "2026-03")["amount"], 2000.0)
        self.assertEqual(
            result["unmapped_categories"],
            [{"name": "(ไม่มีกลุ่มสินค้า) รหัสขึ้นต้น ZZ", "amount": 1000.0, "lines": 1}],
        )

    def test_machines_skip_department_and_other_codes(self):
        po = self.po("PO-M", self.s1, datetime.date(2026, 4, 1), "300")
        for code, name in [("A18", "พัสดุ"), ("OTHER", "อื่นๆ"), ("S2", "CAT950H")]:
            car = BaseCar.objects.create(code=code, name=name)
            requisit = Requisition.objects.create(
                name=self.user, chief_approve_user_name=self.user, supplies_approve_user_name=self.user,
                branch_company=self.s1, car=car,
            )
            self.line(po, self.filter, "100", requisit=requisit)

        result = collect_po_spend_summary(START, END)

        self.assertEqual(result["machines"], [{"company": "S1", "month": "2026-04", "count": 1}])


class SeedOilPrice2026TestCase(TestCase):
    """migration 0167: ราคา B7 ย้อนหลังปี 2026 จากหน้าประวัติราคาของบางจาก"""

    def test_monthly_averages_match_reference_html_and_keep_existing_days(self):
        import importlib

        from django.apps import apps

        clear_seeded_oil_prices()
        MarketOilPriceDaily.objects.create(date=datetime.date(2026, 2, 1), product_name="x", price="99.00", is_manual=True)
        importlib.import_module("stock.migrations.0167_seed_market_oil_price_2026").seed(apps, None)

        self.assertEqual(MarketOilPriceDaily.objects.get(date=datetime.date(2026, 2, 1)).price, Decimal("99.00"))
        self.assertEqual(MarketOilPriceDaily.objects.filter(date__year=2026).count(), 330)
        months = {m.month.month: m.price for m in MarketOilPriceMonthly.objects.filter(month__year=2026)}
        expected = {1: "29.94", 3: "32.10", 4: "44.13", 5: "41.13", 6: "39.25", 7: "36.05", 8: "37.59", 9: "40.26"}
        for month, price in expected.items():
            self.assertEqual(months[month], Decimal(price), month)
