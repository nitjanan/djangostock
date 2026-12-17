"""ยอดเบิกพัสดุ (ใบจ่ายสินค้าภายใน อะไหล่ + น้ำมัน ของ Express, pg_db) แยกหมวดค่าใช้จ่าย สำหรับ dashboard

หน้า Machine Maintenance ของ fleet dashboard ใช้ดูค่าซ่อมบำรุงต่อแห่ง/ต่อเครื่อง และบาท/ตัน
รวมต่อ (บริษัท, เดือน, รถ, หมวด) ไม่ส่งรายบรรทัด:
- ใบอะไหล่ (invoice_code) และใบน้ำมัน (oi_invoice_code) ของทุกบริษัท
- รถ: เลขใบแจ้งซ่อมใน note3 ก่อน ไม่เจอค่อยใช้ remark (เหมือน getapiExpRepairAll)
  จับคู่รถไม่ได้ ส่ง car_id = None พร้อม remark (= ศูนย์ต้นทุน/รถที่ยังไม่ได้ตั้งค่า) ยอดรวมของแห่งจึงไม่หาย
- หมวด (ISSUE_KINDS) ดูจาก stktyp ก่อน แล้วค่อยดูรหัสสินค้า ดู issue_kind()
"""
from collections import defaultdict

from django.db import connections

from .car_match import build_car_maps
from .exp_car import maintenance_cars, resolve_exp_car
from .models import BaseBranchCompany, BaseCar

PARTS, FUEL, SERVICE, LUBE, GREASE = "parts", "fuel", "service", "lube", "grease"
EXPLOSIVE = "explosive"
ISSUE_KINDS = (PARTS, FUEL, SERVICE, LUBE, GREASE, EXPLOSIVE)

# stktyp ของ Express แต่ละบริษัทสะกดไม่เหมือนกัน (ชุดเดียวกับ carLogFluidField ใน views.py)
FUEL_STKTYP = {"น้ำมันดีเซล", "ดีเซล", "น้ำมัน", "เบนซิล"}
LUBE_STKTYP = {"น้ำมันหล่อลื่น", "น้ำมันหล่อ", "นำมันหล่อลื่น"}
# รหัสค่าบริการ/งานจ้าง (RE-) และงาน PM ภายนอก (SV-) เบิกผ่านใบจ่ายเหมือนอะไหล่
SERVICE_PREFIXES = ("RE-", "SV-")
# วัตถุระเบิด (stktyp วัตถุระเบิด หรือกลุ่มสินค้า BB- ที่ไม่มี stktyp) ต้นทุนการผลิต ไม่ใช่ค่าซ่อมบำรุง
EXPLOSIVE_STKTYP = {"วัตถุระเบิด"}
EXPLOSIVE_PREFIXES = ("BB-",)
# เลขเอกสารชุดเพิ่มนอกจาก invoice_code / oi_invoice_code ของบริษัท (รหัส BaseBranchCompany)
# Y2 ทุ่งใหญ่: "Oท" = ใบเบิกวัตถุระเบิดของเหมืองเสี่ยอ้อ (เหมืองย่อยของทุ่งใหญ่ ไม่มีบริษัทของตัวเอง)
EXTRA_PREFIXES = {"Y2": ("Oท",)}

LITRE_UNITS = {"ลิตร", "ล.", "ล", "l", "ltr", "litre", "liter", "litres", "liters"}

SQL = """
    SELECT
        TRIM(nh.remark) AS remark,
        TRIM(nh.note3) AS note3,
        EXTRACT(YEAR FROM nh.docdat) AS y,
        EXTRACT(MONTH FROM nh.docdat) AS m,
        TRIM(nd.stkcod) AS stkcod,
        TRIM(nd.stktyp) AS stktyp,
        TRIM(nd.unitnam) AS unitnam,
        SUM(nd.ordqty) AS qty,
        SUM(nd.trnval) AS amount,
        COUNT(*) AS lines
    FROM "OESTNH" nh
    JOIN "OESTND" nd
        ON nd.docnum = nh.docnum
        AND nd.comcod = nh.comcod
    WHERE
        nh.comcod = %s
        AND ({prefixes})
        AND nh.docdat BETWEEN %s AND %s
    GROUP BY 1, 2, 3, 4, 5, 6, 7
"""

COLUMNS = ("remark", "note3", "year", "month", "stkcod", "stktyp", "unit", "qty", "amount", "lines")


def issue_kind(stkcod, stktyp):
    """หมวดของรายการเบิก: น้ำมันเชื้อเพลิง / น้ำมันหล่อลื่น / จารบี / ค่าบริการ / วัตถุระเบิด /
    อะไหล่และวัสดุ"""
    typ = (stktyp or "").strip()
    code = (stkcod or "").strip().upper()
    if typ in FUEL_STKTYP or code.startswith("OL"):
        return FUEL
    if typ in LUBE_STKTYP or code.startswith("OT"):
        return GREASE if code.startswith("OT-GE") else LUBE
    # BB- ดูรหัสเฉพาะเมื่อไม่มี stktyp: อุปกรณ์เจาะ (ก้านเจาะ หัวเจาะ สายคอนเน็ตติ้ง) ที่ตั้งเป็นอะไหล่/
    # สิ้นเปลือง นับเป็นอะไหล่ ให้ตรงกับรายงานค่าใช้จ่ายพัสดุ (exportExcelByIVExpense แยกคอลัมน์ตาม stktyp)
    if typ in EXPLOSIVE_STKTYP or (not typ and code.startswith(EXPLOSIVE_PREFIXES)):
        return EXPLOSIVE
    if "บริการ" in typ or code.startswith(SERVICE_PREFIXES):
        return SERVICE
    return PARTS


def issue_prefixes(b_com):
    """คำนำหน้าเลขเอกสารใบจ่ายของบริษัท (เรียงแล้ว ไม่ซ้ำ)"""
    codes = {b_com.invoice_code, b_com.oi_invoice_code, *EXTRA_PREFIXES.get(b_com.code, ())}
    return sorted(p for p in codes if p)


def is_litre(unit):
    return (unit or "").strip().lower() in LITRE_UNITS


def query_lines(b_com, start_date, end_date):
    """รายการเบิกของบริษัทเดียว รวมต่อ (remark, note3, เดือน, สินค้า) เป็น list ของ dict ตาม COLUMNS"""
    prefixes = issue_prefixes(b_com)
    if not prefixes or not b_com.affiliated:
        return []
    sql = SQL.format(prefixes=" OR ".join(["nh.docnum LIKE %s"] * len(prefixes)))
    params = [b_com.affiliated.name, *[f"{p}%" for p in prefixes], start_date, end_date]
    with connections["pg_db"].cursor() as cursor:
        cursor.execute(sql, params)
        return [dict(zip(COLUMNS, row)) for row in cursor.fetchall()]


def build_issue_rows(lines_by_company, ma_cars, name_map, code_map):
    """รวมรายการเบิกเป็นแถวของ API ต่อ (บริษัท, เดือน, รถ หรือ remark ที่จับคู่ไม่ได้, หมวด)

    lines_by_company: [(branch_company_id, [line, ...]), ...]
    """
    totals = defaultdict(lambda: {"amount": 0.0, "litres": 0.0, "lines": 0})
    cars = {}
    for branch_company_id, lines in lines_by_company:
        for line in lines:
            car = resolve_exp_car(line["remark"], line["note3"], ma_cars, name_map, code_map)
            kind = issue_kind(line["stkcod"], line["stktyp"])
            month = f"{int(line['year']):04d}-{int(line['month']):02d}-01"
            if car:
                cars[car["id"]] = car
                key = (branch_company_id, month, car["id"], "", kind)
            else:
                remark = " ".join((line["remark"] or "").split())  # remark มักมี NBSP ปน
                key = (branch_company_id, month, None, remark, kind)
            total = totals[key]
            total["amount"] += float(line["amount"] or 0)
            total["lines"] += int(line["lines"] or 0)
            if kind == FUEL and is_litre(line["unit"]):
                total["litres"] += float(line["qty"] or 0)
    rows = []
    for (branch_company_id, month, car_id, remark, kind), total in sorted(
        totals.items(), key=lambda kv: (str(kv[0][0]), kv[0][1], kv[0][2] or 0, kv[0][3], kv[0][4])
    ):
        rows.append({
            "branch_company": branch_company_id,
            "month": month,
            "car_id": car_id,
            "car_dep": cars[car_id]["car_dep"] if car_id else None,
            "remark": remark,
            "kind": kind,
            "amount": round(total["amount"], 2),
            "litres": round(total["litres"], 2),
            "lines": total["lines"],
        })
    return rows


def collect_issue_summary(start_date, end_date):
    companies = BaseBranchCompany.objects.exclude(code="ALL").select_related("affiliated")
    lines_by_company = [(b.id, query_lines(b, start_date, end_date)) for b in companies]
    name_map, code_map = build_car_maps([
        {"id": c["id"], "name": c["name"], "code": (c["code"] or "").strip(), "car_dep": c["car_dep"]}
        for c in BaseCar.objects.values("id", "name", "code", "car_dep")
    ])
    ma_cars = maintenance_cars(line["note3"] for _, lines in lines_by_company for line in lines)
    return build_issue_rows(lines_by_company, ma_cars, name_map, code_map)


# รายบรรทัด สำหรับรายงานเครื่องจักร (12 เดือน x กลุ่มสินค้า) และภาพรวมกลุ่มสินค้าของ dashboard
LINES_SQL = """
    SELECT
        TRIM(nh.remark) AS remark,
        TRIM(nh.note3) AS note3,
        nh.docdat,
        TRIM(nh.docnum) AS docnum,
        TRIM(nd.stkcod) AS stkcod,
        TRIM(nd.stktyp) AS stktyp,
        TRIM(nd.stkdes) AS stkdes,
        TRIM(g.stkth) AS stkth,
        TRIM(nd.unitnam) AS unitnam,
        nd.ordqty AS qty,
        nd.trnval AS amount
    FROM "OESTNH" nh
    JOIN "OESTND" nd
        ON nd.docnum = nh.docnum
        AND nd.comcod = nh.comcod
    -- ชื่อสินค้าจากทะเบียนสินค้า (บางบริษัทพิมพ์ stkdes เป็นหมายเหตุ เช่น "โรงโม่3:SM3")
    LEFT JOIN LATERAL (
        SELECT stkth FROM "ICGOODS" g
        WHERE g.stkcod = nd.stkcod
        ORDER BY (g.comcod = nd.comcod) DESC
        LIMIT 1
    ) g ON TRUE
    WHERE
        nh.comcod = %s
        AND ({prefixes})
        AND nh.docdat BETWEEN %s AND %s
    ORDER BY nh.docdat, nh.docnum, nd.seqnum
"""

LINE_COLUMNS = (
    "remark", "note3", "date", "docnum", "stkcod", "stktyp", "stkdes", "stkth", "unit", "qty",
    "amount",
)


def query_issue_lines(b_com, start_date, end_date):
    """บรรทัดใบเบิกของบริษัทเดียว (ไม่รวมกลุ่ม) เป็น list ของ dict ตาม LINE_COLUMNS"""
    prefixes = issue_prefixes(b_com)
    if not prefixes or not b_com.affiliated:
        return []
    sql = LINES_SQL.format(prefixes=" OR ".join(["nh.docnum LIKE %s"] * len(prefixes)))
    params = [b_com.affiliated.name, *[f"{p}%" for p in prefixes], start_date, end_date]
    with connections["pg_db"].cursor() as cursor:
        cursor.execute(sql, params)
        return [dict(zip(LINE_COLUMNS, row)) for row in cursor.fetchall()]


def build_issue_line_rows(lines_by_company, ma_cars, name_map, code_map):
    """บรรทัดใบเบิกพร้อมรถ/หมวด (กติกาเดียวกับ build_issue_rows) สำหรับ API รายบรรทัด"""
    rows = []
    for branch_company_id, lines in lines_by_company:
        for line in lines:
            car = resolve_exp_car(line["remark"], line["note3"], ma_cars, name_map, code_map)
            rows.append({
                "branch_company": branch_company_id,
                "date": str(line["date"]),
                "docnum": line["docnum"] or "",
                "car_id": car["id"] if car else None,
                "car_dep": car["car_dep"] if car else None,
                "remark": "" if car else " ".join((line["remark"] or "").split()),
                "kind": issue_kind(line["stkcod"], line["stktyp"]),
                "stkcod": line["stkcod"] or "",
                # ชื่อสินค้า = ทะเบียนสินค้าก่อน ไม่มีค่อยใช้ข้อความในบรรทัด (note = ข้อความในบรรทัด)
                "stkdes": " ".join((line.get("stkth") or line["stkdes"] or "").split()),
                "note": " ".join((line["stkdes"] or "").split()),
                "unit": line["unit"] or "",
                "qty": round(float(line["qty"] or 0), 3),
                "amount": round(float(line["amount"] or 0), 2),
            })
    return rows


def _car_maps():
    return build_car_maps([
        {"id": c["id"], "name": c["name"], "code": (c["code"] or "").strip(), "car_dep": c["car_dep"]}
        for c in BaseCar.objects.values("id", "name", "code", "car_dep")
    ])


def collect_issue_lines(start_date, end_date):
    companies = BaseBranchCompany.objects.exclude(code="ALL").select_related("affiliated")
    lines_by_company = [(b.id, query_issue_lines(b, start_date, end_date)) for b in companies]
    name_map, code_map = _car_maps()
    ma_cars = maintenance_cars(line["note3"] for _, lines in lines_by_company for line in lines)
    return build_issue_line_rows(lines_by_company, ma_cars, name_map, code_map)
