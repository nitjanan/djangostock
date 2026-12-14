from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from stock.car_match import build_car_maps, resolve_car
from stock.models import BaseCar, BaseCarRemarkMap

CARS = [
    {'id': 1, 'name': 'PC210', 'code': 'P6'},
    {'id': 2, 'name': 'ผพ 2834', 'code': 'PJ2-2'},
    {'id': 3, 'name': 'ผพ2834', 'code': 'MT46'},
    {'id': 4, 'name': 'ผต-2079', 'code': 'T9'},
]


class RemarkMapMatchTestCase(SimpleTestCase):

    def match(self, remark, remark_map):
        car = resolve_car(remark, *build_car_maps(CARS, remark_map=remark_map))
        return car and car['id']

    def test_unmatched_without_map(self):
        # code ต่อท้ายด้วย -ชื่อ, ทะเบียนซ้ำ 2 คัน, พิมพ์ผิด: จับคู่อัตโนมัติไม่ได้
        for remark in ['PC210:P6-จำรัส', 'ผพ-2834', 'ผต 2049']:
            self.assertIsNone(self.match(remark, {}), remark)

    def test_map_by_normalized_remark(self):
        remark_map = {'PC210P6จำรัส': 1, 'ผพ2834': 3, 'ผต2049': 4}
        self.assertEqual(self.match('PC210:P6-จำรัส', remark_map), 1)
        self.assertEqual(self.match(' ผพ 2834 ', remark_map), 3)
        self.assertEqual(self.match('ผต-2049', remark_map), 4)
        self.assertEqual(self.match('ผต\xa02049', remark_map), 4)

    def test_map_wins_over_automatic_match_and_ignores_unknown_car(self):
        self.assertEqual(self.match('ผต-2079', {'ผต2079': 1}), 1)
        self.assertEqual(self.match('ผต-2079', {'ผต2079': 999}), 4)  # รถที่ไม่มีในรายการ -> กติกาเดิม


class RemarkMapModelTestCase(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.car = BaseCar.objects.create(code='P6', name='PC210')

    def test_saves_normalized_key_and_is_loaded_by_default(self):
        BaseCarRemarkMap.objects.create(remark='PC210:P6-จำรัส', car=self.car)
        self.assertEqual(BaseCarRemarkMap.objects.get().remark_key, 'PC210P6จำรัส')
        cars = BaseCar.objects.values('id', 'name', 'code')
        car = resolve_car('PC210 : P6 - จำรัส', *build_car_maps(cars))
        self.assertEqual(car['id'], self.car.id)

    def test_same_normalized_remark_is_rejected(self):
        BaseCarRemarkMap.objects.create(remark='ผต 2049', car=self.car)
        dup = BaseCarRemarkMap(remark='ผต-2049', car=self.car)
        with self.assertRaises(ValidationError) as ctx:
            dup.full_clean()
        self.assertIn('Map ไว้แล้ว', str(ctx.exception))

    def test_blank_key_is_rejected(self):
        with self.assertRaises(ValidationError):
            BaseCarRemarkMap(remark=' - ', car=self.car).full_clean()


@override_settings(STATICFILES_STORAGE="django.contrib.staticfiles.storage.StaticFilesStorage")
class RemarkMapAdminTestCase(TestCase):

    def setUp(self):
        self.client.force_login(User.objects.create_superuser('boss', 'boss@example.com', 'pass-1234'))
        session = self.client.session
        session['company_code'] = 'ALL'
        session.save()

    def test_add_form_prefills_remark(self):
        res = self.client.get(reverse('admin:stock_basecarremarkmap_add'), {'remark': 'PC210:P6-จำรัส'})
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'value="PC210:P6-จำรัส"')
