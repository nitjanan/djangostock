from django.test import SimpleTestCase

from stock.views import carLogFluidField


class CarLogFluidFieldTestCase(SimpleTestCase):
    """จับคู่รายการ express (stktyp + รหัสสินค้า) กับคอลัมน์น้ำมัน/ของเหลวในรายงานบันทึกการใช้รถประจำวัน"""

    def test_diesel_by_stktyp(self):
        self.assertEqual(carLogFluidField('OL-Q1-001           ', 'น้ำมันดีเซล'), 'oil')
        self.assertEqual(carLogFluidField('OL-Q1-001', 'ดีเซล'), 'oil')
        self.assertEqual(carLogFluidField('OL-Q1-001', 'น้ำมัน'), 'oil')
        self.assertEqual(carLogFluidField('OL-Q1-001', 'น้ำมันดีเซล   '), 'oil')

    def test_benzine_by_stktyp(self):
        self.assertEqual(carLogFluidField('OL-Q0-002', 'เบนซิล'), 'gas')

    def test_fuel_code_with_other_stktyp_is_ignored(self):
        # ดู stktyp ก่อน รหัสน้ำมันที่ลง stktyp เป็นอะไหล่ ไม่นับ
        self.assertIsNone(carLogFluidField('OL-Q0-003', 'อะไหล่'))

    def test_lubricants_split_by_code(self):
        for typ in ('น้ำมันหล่อลื่น', 'น้ำมันหล่อ', 'นำมันหล่อลื่น'):
            self.assertEqual(carLogFluidField('OT-GL-001', typ), 'engine')
            self.assertEqual(carLogFluidField('OT-GH-005', typ), 'hydraulic')
            self.assertEqual(carLogFluidField('OT-GE-001', typ), 'grease')
            self.assertIsNone(carLogFluidField('OT-GG-005', typ))  # น้ำมันเกียร์ ไม่มีคอลัมน์

    def test_lubricant_code_with_other_stktyp_is_ignored(self):
        self.assertIsNone(carLogFluidField('OT-GE-031', 'อะไหล่'))

    def test_coolant_and_distilled_water_by_code(self):
        self.assertEqual(carLogFluidField('GE-G0-009', 'อะไหล่'), 'coolant')
        self.assertEqual(carLogFluidField('GE-G0-342', ''), 'coolant')
        self.assertEqual(carLogFluidField('ge-g0-006', 'อะไหล่'), 'DW_water')

    def test_other_items_are_ignored(self):
        self.assertIsNone(carLogFluidField('SF-G0-006', 'สิ้นเปลือง'))
        self.assertIsNone(carLogFluidField(None, None))
