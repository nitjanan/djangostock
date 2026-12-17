from django.test import SimpleTestCase

from stock.car_match import build_car_maps
from types import SimpleNamespace

from stock.exp_issue_summary import (
    build_issue_line_rows,
    build_issue_rows,
    issue_kind,
    issue_prefixes,
)


def line(remark, stkcod, amount, stktyp="อะไหล่", qty=1, unit="ชิ้น", note3="", month=6, lines=1):
    return {
        "remark": remark, "note3": note3, "year": 2026, "month": month, "stkcod": stkcod,
        "stktyp": stktyp, "unit": unit, "qty": qty, "amount": amount, "lines": lines,
    }


class IssueKindTest(SimpleTestCase):
    def test_kinds(self):
        self.assertEqual(issue_kind("OL-Q1-001", "น้ำมันดีเซล"), "fuel")
        self.assertEqual(issue_kind("OL-Q1-001", ""), "fuel")  # stktyp ว่าง ดูรหัสสินค้า
        self.assertEqual(issue_kind("XX-1", "ดีเซล"), "fuel")
        self.assertEqual(issue_kind("OT-GL-001", "น้ำมันหล่อลื่น"), "lube")
        self.assertEqual(issue_kind("ot-ge-002", ""), "grease")
        self.assertEqual(issue_kind("RE-G0-001", "อะไหล่"), "service")
        self.assertEqual(issue_kind("AR-G0-049", "ค่าบริการ"), "service")
        self.assertEqual(issue_kind("TR-G0-010", "อะไหล่"), "parts")
        self.assertEqual(issue_kind("BB-G0-014", "วัตถุระเบิด"), "explosive")
        # อุปกรณ์เจาะกลุ่ม BB- ที่ Express ตั้งเป็นอะไหล่/สิ้นเปลือง (ก้านเจาะ หัวเจาะ สายคอนเน็ตติ้ง)
        # นับเป็นอะไหล่ ตามรายงานค่าใช้จ่ายพัสดุ ส่วน BB- ที่ไม่มี stktyp ยังเป็นวัตถุระเบิด
        self.assertEqual(issue_kind("BB-G0-019", "อะไหล่"), "parts")
        self.assertEqual(issue_kind("BB-G0-015", "สิ้นเปลือง"), "parts")
        self.assertEqual(issue_kind("BB-G0-012", ""), "explosive")
        self.assertEqual(issue_kind(None, None), "parts")


class BuildIssueRowsTest(SimpleTestCase):
    def setUp(self):
        self.name_map, self.code_map = build_car_maps([
            {"id": 1, "name": "ตฆ-551 ชบ", "code": "J6", "car_dep": 3},
        ])

    def test_groups_by_car_month_and_kind_and_keeps_unmatched_remark(self):
        rows = build_issue_rows(
            [("10", [
                line("ตฆ551ชบ:J6", "TR-1", 100, lines=2),
                line("ตฆ551ชบ:J6", "TR-2", 50.5),
                line("ตฆ551ชบ:J6", "OL-Q1-001", 300, stktyp="น้ำมันดีเซล", qty=10, unit="ลิตร"),
                line("โรงซ่อม", "GE-1", 20),
            ])],
            {}, self.name_map, self.code_map,
        )
        self.assertEqual(rows, [
            {"branch_company": "10", "month": "2026-06-01", "car_id": None, "car_dep": None,
             "remark": "โรงซ่อม", "kind": "parts", "amount": 20.0, "litres": 0.0, "lines": 1},
            {"branch_company": "10", "month": "2026-06-01", "car_id": 1, "car_dep": 3,
             "remark": "", "kind": "fuel", "amount": 300.0, "litres": 10.0, "lines": 1},
            {"branch_company": "10", "month": "2026-06-01", "car_id": 1, "car_dep": 3,
             "remark": "", "kind": "parts", "amount": 150.5, "litres": 0.0, "lines": 3},
        ])

    def test_ticket_in_note3_wins_and_fuel_not_in_litres_has_no_volume(self):
        ma_cars = {"MJ16906039": {"id": 7, "name": "x", "code": "T1", "car_dep": 2}}
        rows = build_issue_rows(
            [("10", [line("ตฆ551ชบ:J6", "OL-1", 90, stktyp="ดีเซล", qty=3, unit="ถัง",
                          note3="MJ16906039")])],
            ma_cars, self.name_map, self.code_map,
        )
        self.assertEqual([(r["car_id"], r["kind"], r["litres"]) for r in rows], [(7, "fuel", 0.0)])


class BuildIssueLineRowsTest(SimpleTestCase):
    def test_each_line_gets_car_and_kind_and_unmatched_keeps_remark(self):
        name_map, code_map = build_car_maps([
            {"id": 1, "name": "ตฆ-551 ชบ", "code": "J6", "car_dep": 3},
        ])
        base = {"note3": "", "date": "2026-06-03", "docnum": "IV001", "stktyp": "อะไหล่",
                "unit": "ชิ้น", "qty": 2, "amount": 150}
        rows = build_issue_line_rows(
            [("10", [
                {**base, "remark": "ตฆ551ชบ:J6", "stkcod": "TR-I0-1", "stkdes": "ไส้กรอง  อากาศ",
                 "stkth": None},
                {**base, "remark": "ตฆ551ชบ:J6", "stkcod": "FA-1", "stkdes": "โรงโม่3:SM3",
                 "stkth": "แผ่นเหล็ก"},
                {**base, "remark": "โรงซ่อม\xa0A", "stkcod": "OT-GE-002", "stkdes": "จารบี",
                 "stkth": None},
            ])],
            {}, name_map, code_map,
        )
        self.assertEqual(rows[0]["car_id"], 1)
        self.assertEqual(rows[0]["car_dep"], 3)
        self.assertEqual(rows[0]["remark"], "")
        self.assertEqual(rows[0]["kind"], "parts")
        self.assertEqual(rows[0]["stkdes"], "ไส้กรอง อากาศ")
        self.assertEqual((rows[1]["stkdes"], rows[1]["note"]), ("แผ่นเหล็ก", "โรงโม่3:SM3"))
        self.assertEqual(rows[2]["car_id"], None)
        self.assertEqual(rows[2]["remark"], "โรงซ่อม A")
        self.assertEqual(rows[2]["kind"], "grease")
        self.assertEqual((rows[2]["qty"], rows[2]["amount"], rows[2]["date"]), (2.0, 150.0, "2026-06-03"))


class IssuePrefixesTest(SimpleTestCase):
    def test_extra_series_for_sub_site(self):
        y2 = SimpleNamespace(code="Y2", invoice_code="O5", oi_invoice_code="O6")
        self.assertEqual(issue_prefixes(y2), ["O5", "O6", "Oท"])  # Oท = วัตถุระเบิดเสี่ยอ้อ
        b1 = SimpleNamespace(code="B1", invoice_code="OU", oi_invoice_code=None)
        self.assertEqual(issue_prefixes(b1), ["OU"])
