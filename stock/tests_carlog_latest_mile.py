import datetime

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from stock.models import BaseAddress, BaseBranchCompany, BaseCar, BranchCompanyBaseAdress, CarLogbook, UserProfile


class CarLatestMileTestCase(TestCase):
    """หน้าเพิ่มบันทึกการใช้รถ ดึงไมล์เริ่มต้นจากเลขไมล์ล่าสุดของทะเบียนนั้น (/carLatestMile/)"""

    @classmethod
    def setUpTestData(cls):
        cls.ho = BaseBranchCompany.objects.create(id="1", code="HO", name="Head Office")
        address = BaseAddress.objects.create(name_th="Test Co", address="1 Test Rd")
        BranchCompanyBaseAdress.objects.create(branch_company=cls.ho, address=address)
        cls.car = BaseCar.objects.create(code="C1", name="Truck1")
        cls.other_car = BaseCar.objects.create(code="C2", name="Truck2")
        cls.user = User.objects.create_user(username="mile_user", password="pw")
        UserProfile.objects.create(user=cls.user).branch_company.add(cls.ho)

    def _cl(self, day, car=None, **kwargs):
        return CarLogbook.objects.create(
            branch_company=self.ho, car=car or self.car, created=datetime.date(2026, 11, day), **kwargs
        )

    def _get(self, car):
        client = Client()
        client.force_login(self.user)
        session = client.session
        session["company_code"] = "HO"
        session.save()
        return client.get(reverse("carLatestMile"), {"id_car": car.id if car else ""}).json()

    def test_uses_mile_end_of_latest_record(self):
        self._cl(1, mile_start=100, mile_end=150)
        latest = self._cl(3, mile_start=150, mile_end=210)
        self._cl(2, mile_start=150, mile_end=180)  # คีย์ทีหลังแต่วันที่เก่ากว่า
        self._cl(5, car=self.other_car, mile_start=900, mile_end=999)

        data = self._get(self.car)
        self.assertEqual(data["mile"], "210")
        self.assertEqual(data["created"], "03/11/2026")
        self.assertEqual(data["ref_no"], latest.ref_no)

    def test_same_day_uses_last_saved(self):
        self._cl(4, mile_start=100, mile_end=150)
        self._cl(4, mile_start=150, mile_end=175.5)
        self.assertEqual(self._get(self.car)["mile"], "175.5")

    def test_roi_record_uses_last_trip(self):
        self._cl(1, mile_start_job1=100, mile_end_job1=120, mile_start_job2=120, mile_end_job2=160)
        self.assertEqual(self._get(self.car)["mile"], "160")

    def test_cancelled_records_are_skipped(self):
        self._cl(1, mile_start=100, mile_end=150)
        self._cl(2, mile_start=150, mile_end=999, is_cancel=True)
        self.assertEqual(self._get(self.car)["mile"], "150")

    def test_no_record_or_no_car(self):
        self.assertIsNone(self._get(self.car)["mile"])
        self.assertIsNone(self._get(None)["mile"])
