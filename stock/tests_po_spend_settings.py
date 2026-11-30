import datetime
import json
from decimal import Decimal
from unittest import mock

from django.contrib.auth.models import Group, User
from django.test import TestCase, override_settings
from django.urls import reverse

from stock.models import (
    BaseBranchCompany,
    Category,
    MarketOilPriceDaily,
    MarketOilPriceMonthly,
    PoSpendType,
    PoSpendTypeCategory,
    PoSpendTypePrefix,
    Product,
    UserProfile,
)


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class PoSpendSettingsTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        BaseBranchCompany.objects.create(id="00", code="ALL", name="ทั้งหมด")
        cls.member = User.objects.create_user(username="pos_member", password="x")
        cls.member.groups.add(Group.objects.get_or_create(name="POSpend")[0])  # migration 0166 สร้างไว้แล้ว
        cls.other = User.objects.create_user(username="pos_other", password="x")
        for user in (cls.member, cls.other):
            UserProfile.objects.create(user=user)
        cls.fuel = PoSpendType.objects.get(code="fuel")
        cls.parts = PoSpendType.objects.get(code="parts")
        cls.oil_cat = Category.objects.create(name="หมวดน้ำมันดีเซล", slug="diesel")
        cls.new_cat = Category.objects.create(name="หมวดใหม่", slug="new")

    def login(self, user):
        self.client.force_login(user)
        session = self.client.session
        session["company_code"] = "ALL"
        session.save()

    # ------------------------------------------------------------ สิทธิ์

    def test_only_superuser_and_po_spend_group(self):
        for name in ("poSpendCategoryMap", "poSpendOilPrice"):
            self.login(self.other)
            self.assertRedirects(self.client.get(reverse(name)), reverse("home"), fetch_redirect_response=False)
            self.login(self.member)
            self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_sidebar_menu_only_for_members(self):
        self.login(self.member)
        self.assertContains(self.client.get(reverse("poSpendOilPrice")), "Dashboard PO")
        self.login(self.other)
        self.assertNotContains(self.client.get(reverse("home"), follow=True), "poSpendSubmenu")

    # ------------------------------------------------------ จับคู่กลุ่มสินค้า

    def test_mapping_page_creates_rows_for_new_categories_and_saves(self):
        self.login(self.member)
        response = self.client.get(reverse("poSpendCategoryMap"))
        self.assertContains(response, "หมวดใหม่")
        oil_row = PoSpendTypeCategory.objects.get(category=self.oil_cat)
        new_row = PoSpendTypeCategory.objects.get(category=self.new_cat)

        response = self.client.post(reverse("poSpendCategoryMap") + "?show=all", {
            f"type_{oil_row.id}": str(self.fuel.id),
            f"type_{new_row.id}": "99999",  # ประเภทที่ไม่มีอยู่ = ยังไม่จับคู่
        })
        self.assertRedirects(response, reverse("poSpendCategoryMap") + "?show=all", fetch_redirect_response=False)
        oil_row.refresh_from_db()
        new_row.refresh_from_db()
        self.assertEqual((oil_row.spend_type_id, new_row.spend_type_id), (self.fuel.id, None))

    def test_unmapped_filter(self):
        PoSpendTypeCategory.objects.update_or_create(category=self.oil_cat, defaults={"spend_type": self.fuel})
        self.login(self.member)
        response = self.client.get(reverse("poSpendCategoryMap"), {"show": "unmapped"})
        self.assertContains(response, "หมวดใหม่")
        self.assertNotContains(response, "หมวดน้ำมันดีเซล")

    # ----------------------------------------------------- ราคาน้ำมันรายเดือน

    def post_price(self, **data):
        self.login(self.member)
        return self.client.post(reverse("poSpendOilPrice"), data)

    def test_save_manual_price_marks_month_manual(self):
        self.post_price(action="save", month="2026-03", price="32.10")
        month = MarketOilPriceMonthly.objects.get()
        self.assertEqual((month.month, month.price, month.is_manual), (datetime.date(2026, 3, 1), Decimal("32.10"), True))

        self.post_price(action="save", month="2026-03", price="33")
        self.assertEqual(MarketOilPriceMonthly.objects.get().price, Decimal("33.00"))

    def test_invalid_price_is_rejected(self):
        for month, price in [("2026-03", "abc"), ("2026-03", "0"), ("bad", "30")]:
            self.post_price(action="save", month=month, price=price)
        self.assertFalse(MarketOilPriceMonthly.objects.exists())

    def test_reset_uses_daily_average_or_removes_month(self):
        for day, price in [(1, "40.00"), (2, "41.00")]:
            MarketOilPriceDaily.objects.create(date=datetime.date(2026, 11, day), product_name="x", price=price)
        MarketOilPriceMonthly.objects.create(month=datetime.date(2026, 11, 1), price="30.00", is_manual=True)
        MarketOilPriceMonthly.objects.create(month=datetime.date(2026, 2, 1), price="29.94", is_manual=True)

        self.post_price(action="reset", month="2026-11")
        self.post_price(action="reset", month="2026-02")

        november = MarketOilPriceMonthly.objects.get()
        self.assertEqual((november.price, november.days, november.is_manual), (Decimal("40.50"), 2, False))

    def test_fetch_today_button(self):
        response = mock.Mock()
        response.json.return_value = [{"OilList": json.dumps([{"OilName": "ไฮดีเซล S", "PriceToday": 39.34}])}]
        with mock.patch("stock.oil_price.requests.get", return_value=response):
            self.post_price(action="fetch")
        self.assertEqual(MarketOilPriceDaily.objects.get().price, Decimal("39.34"))

    def test_daily_prices_of_selected_month_with_change(self):
        for day, price in [(datetime.date(2026, 10, 31), "40.00"), (datetime.date(2026, 11, 1), "40.50"), (datetime.date(2026, 11, 2), "40.20")]:
            MarketOilPriceDaily.objects.create(date=day, product_name="ไฮดีเซล S", price=price)
        MarketOilPriceMonthly.objects.create(month=datetime.date(2026, 11, 1), price="40.35", days=2)
        self.login(self.member)

        response = self.client.get(reverse("poSpendOilPrice"))  # ไม่ระบุเดือน = เดือนล่าสุด
        self.assertEqual(response.context["selected_month"], datetime.date(2026, 11, 1))
        changes = [(d.date.day, d.change) for d in response.context["daily_rows"]]
        self.assertEqual(changes, [(1, Decimal("0.50")), (2, Decimal("-0.30"))])

        response = self.client.get(reverse("poSpendOilPrice"), {"month": "2026-10"})
        self.assertEqual([d.change for d in response.context["daily_rows"]], [None])

    def test_edit_and_add_daily_price_recomputes_month(self):
        MarketOilPriceDaily.objects.create(date=datetime.date(2026, 11, 1), product_name="ไฮดีเซล S", price="40.00")
        recompute = MarketOilPriceMonthly.objects.create(month=datetime.date(2026, 11, 1), price="40.00", days=1)

        response = self.post_price(action="save_daily", day="2026-11-01", price="41.00")
        self.assertRedirects(response, reverse("poSpendOilPrice") + "?month=2026-11#daily", fetch_redirect_response=False)
        self.post_price(action="save_daily", day="2026-11-02", price="43.00")  # วันที่ดึงไม่สำเร็จ เพิ่มเอง

        edited = MarketOilPriceDaily.objects.get(date=datetime.date(2026, 11, 1))
        self.assertEqual((edited.price, edited.is_manual), (Decimal("41.00"), True))
        recompute.refresh_from_db()
        self.assertEqual((recompute.price, recompute.days), (Decimal("42.00"), 2))

    def test_daily_edit_keeps_manual_monthly_price(self):
        MarketOilPriceMonthly.objects.create(month=datetime.date(2026, 3, 1), price="32.10", is_manual=True)
        self.post_price(action="save_daily", day="2026-03-05", price="50.00")
        self.assertEqual(MarketOilPriceMonthly.objects.get().price, Decimal("32.10"))

    def test_delete_daily_price(self):
        for day in (1, 2):
            MarketOilPriceDaily.objects.create(date=datetime.date(2026, 11, day), product_name="x", price=f"4{day}.00")
        MarketOilPriceMonthly.objects.create(month=datetime.date(2026, 11, 1), price="41.50", days=2)

        self.post_price(action="delete_daily", day="2026-11-02")
        self.assertEqual(MarketOilPriceMonthly.objects.get().price, Decimal("41.00"))

        self.post_price(action="delete_daily", day="2026-11-01")
        self.assertFalse(MarketOilPriceMonthly.objects.exists())  # ไม่เหลือราคารายวัน = ไม่มีค่าเฉลี่ย

    def test_invalid_daily_input_is_rejected(self):
        self.post_price(action="save_daily", day="27/11/2026", price="40")
        self.post_price(action="save_daily", day="2026-11-27", price="-1")
        self.post_price(action="delete_daily", day="2026-11-27")
        self.assertFalse(MarketOilPriceDaily.objects.exists())

    def test_fetch_does_not_overwrite_hand_edited_day(self):
        today = datetime.date.today()
        MarketOilPriceDaily.objects.create(date=today, product_name="ไฮดีเซล S", price="45.00", is_manual=True)
        response = mock.Mock()
        response.json.return_value = [{"OilList": json.dumps([{"OilName": "ไฮดีเซล S", "PriceToday": 39.34}])}]
        with mock.patch("stock.oil_price.requests.get", return_value=response):
            self.post_price(action="fetch")
        self.assertEqual(MarketOilPriceDaily.objects.get().price, Decimal("45.00"))

    def test_prefix_section_lists_prefixes_of_items_without_category(self):
        Product.objects.create(id="QQ-1", name="ของไม่มีกลุ่ม", slug="qq-1")
        self.login(self.member)
        response = self.client.get(reverse("poSpendCategoryMap"))
        self.assertContains(response, "<code>QQ</code>")
        row = PoSpendTypePrefix.objects.get(prefix="QQ")
        self.assertIsNone(row.spend_type)

        self.client.post(reverse("poSpendCategoryMap"), {f"prefix_{row.id}": str(self.parts.id)})
        row.refresh_from_db()
        self.assertEqual(row.spend_type, self.parts)


class SeedCategoryMapTestCase(TestCase):
    """migration 0166: จับคู่กลุ่มสินค้าตั้งต้นและสร้างกลุ่ม POSpend"""

    def seed(self):
        import importlib

        from django.apps import apps

        migration = importlib.import_module("stock.migrations.0166_seed_po_spend_category_map")
        migration.seed(apps, None)
        return migration

    def test_maps_by_name_and_keeps_existing_choice(self):
        names = {
            "หมวดน้ำมันดีเซล": "fuel",
            "หมวดทรัพย์สิน": "capex",
            "หมวดวัตถุระเบิด&อุปกรณ์เจาะระเบิด": "expl",
            "หมวดวัสดุก่อสร้าง/สี": "const",
            "หมวดอุปกรณ์เครื่องมือช่าง/เครื่องใช้": "office",
            "ค่าบริการต่างๅ": "serv",
            "หมวดน้ำมันหล่อลื่น&สารหล่อลื่น": "parts",
            "ค่าแรง ค่าซ่อม": "parts",
        }
        for i, name in enumerate(names):
            Category.objects.create(name=name, slug=f"seed-{i}")
        kept = Category.objects.create(name="หมวดเลือกเองแล้ว", slug="seed-kept")
        PoSpendTypeCategory.objects.create(category=kept, spend_type=PoSpendType.objects.get(code="office"))

        self.seed()
        self.seed()  # รันซ้ำได้

        got = dict(PoSpendTypeCategory.objects.values_list("category__name", "spend_type__code"))
        for name, code in names.items():
            self.assertEqual(got[name], code, name)
        self.assertEqual(got["หมวดเลือกเองแล้ว"], "office")
        self.assertTrue(Group.objects.filter(name="POSpend").exists())
