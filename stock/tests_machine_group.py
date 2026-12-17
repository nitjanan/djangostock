import importlib

from django.apps import apps
from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework.test import APIClient

from stock.forms import BaseCarAdminForm
from stock.models import BaseCar, BaseCarType, BaseMachineGroup

seed_migration = importlib.import_module("stock.migrations.0175_machine_group_seed")


class MachineGroupSeedTestCase(TestCase):
    """migration ใส่กลุ่ม 20 กลุ่มตาม Mockup และผูกกลุ่มให้รถ/ชนิดรถโดยไม่ทับค่าที่มีอยู่"""

    def test_groups_from_mockup(self):
        self.assertEqual(BaseMachineGroup.objects.count(), 20)
        self.assertEqual(BaseMachineGroup.objects.first().code, "CRP")
        rental = set(BaseMachineGroup.objects.filter(is_rental=True).values_list("code", flat=True))
        self.assertEqual(rental, {"CRR", "CTR"})
        not_machine = set(BaseMachineGroup.objects.filter(is_machine=False).values_list("code", flat=True))
        self.assertEqual(not_machine, {"CC", "SCL", "FAC", "TOOL"})

    def test_assigns_mockup_cars_units_and_type_defaults(self):
        car_id, code, group = seed_migration.CAR_GROUPS[0]
        loader = BaseCarType.objects.create(name="รถตัก")
        mockup_car = BaseCar.objects.create(id=car_id, code=code, name="จาก Mockup")
        other_code = BaseCar.objects.create(id=car_id + 100000, code="ZZ1", name="id ไม่อยู่ใน Mockup")
        unit = BaseCar.objects.create(code="A99", name="หน่วยงาน")
        by_type = BaseCar.objects.create(code="L1", name="รถตัก 1", car_type=loader)
        kept = BaseCar.objects.create(code="L2", name="รถตัก 2", car_type=loader,
                                      machine_group=BaseMachineGroup.objects.get(code="MSC"))

        seed_migration.seed(apps, None)

        def group_of(car):
            car.refresh_from_db()
            return car.machine_group.code if car.machine_group else None

        loader.refresh_from_db()
        self.assertEqual(loader.default_machine_group.code, "WLD")
        self.assertEqual(group_of(mockup_car), group)
        self.assertIsNone(group_of(other_code))
        self.assertEqual(group_of(unit), "CC")
        self.assertEqual(group_of(by_type), "WLD")
        self.assertEqual(group_of(kept), "MSC")

    def test_mockup_car_with_different_code_is_skipped(self):
        car_id, _, _ = seed_migration.CAR_GROUPS[0]
        car = BaseCar.objects.create(id=car_id, code="NOTSAME", name="id ตรงแต่ code ไม่ตรง")

        seed_migration.seed(apps, None)

        car.refresh_from_db()
        self.assertIsNone(car.machine_group)


class BaseCarAdminFormMachineGroupTestCase(TestCase):
    def setUp(self):
        self.wld = BaseMachineGroup.objects.get(code="WLD")
        self.msc = BaseMachineGroup.objects.get(code="MSC")
        self.loader = BaseCarType.objects.create(name="รถตักทดสอบ", default_machine_group=self.wld)

    def form(self, **extra):
        data = {"code": "L9", "name": "รถตัก 9", "car_type": self.loader.id, **extra}
        return BaseCarAdminForm(data=data)

    def test_empty_group_uses_car_type_default(self):
        form = self.form()
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.save().machine_group, self.wld)

    def test_chosen_group_is_kept(self):
        form = self.form(machine_group=self.msc.id)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.save().machine_group, self.msc)

    def test_widget_carries_type_defaults_for_js(self):
        attrs = BaseCarAdminForm().fields["machine_group"].widget.attrs
        self.assertIn(f'"{self.loader.id}": {self.wld.id}', attrs["data-type-defaults"])


class MachineGroupApiTestCase(TestCase):
    """API ที่ fleet dashboard ดึงไป"""

    def setUp(self):
        self.client = APIClient()
        self.client.force_authenticate(User.objects.create_user("api", password="x"))

    def test_machine_group_list(self):
        res = self.client.get(reverse("apiExpBaseMachineGroup"))

        self.assertEqual(res.status_code, 200)
        rows = res.json()["results"]
        self.assertEqual(len(rows), 20)
        self.assertEqual(rows[0], {
            "id": rows[0]["id"], "code": "CRP", "name": "โรงโม่", "color": "#bf812a",
            "sort_order": 1, "is_rental": False, "is_machine": True,
        })

    def test_basecar_api_sends_machine_group(self):
        group = BaseMachineGroup.objects.get(code="EXC")
        BaseCar.objects.create(code="M99", name="รถขุด 99", machine_group=group)
        BaseCar.objects.create(code="M98", name="รถขุด 98")

        res = self.client.get(reverse("apiExpBaseCar"))

        rows = {r["code"]: r for r in res.json()["results"]}
        self.assertEqual(rows["M99"]["machine_group"], group.id)
        self.assertIsNone(rows["M98"]["machine_group"])

    def test_requires_login(self):
        res = APIClient().get(reverse("apiExpBaseMachineGroup"))
        self.assertIn(res.status_code, (401, 403))


@override_settings(STATICFILES_STORAGE="django.contrib.staticfiles.storage.StaticFilesStorage")
class BaseCarAdminPageTestCase(TestCase):
    def test_add_page_loads_machine_group_script(self):
        self.client.force_login(User.objects.create_superuser("admin", "a@example.com", "x"))
        session = self.client.session
        session["company_code"] = "ALL"
        session.save()

        res = self.client.get(reverse("admin:stock_basecar_add"))

        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "stock/js/basecar_machine_group.js")
        self.assertContains(res, "data-type-defaults")
