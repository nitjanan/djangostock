"""ข้อมูลเริ่มต้นของกลุ่มเครื่องจักร

1. กลุ่ม 20 กลุ่มตาม Mockup Machine Maintenance R6.4 (รหัส ชื่อ สี)
2. กลุ่มเริ่มต้นของชนิดรถ/เครื่องจักร (จับคู่ด้วยชื่อ BaseCarType ซึ่ง unique)
3. กลุ่มของรถที่ Mockup จัดไว้แล้ว ใส่เฉพาะคันที่ id และ code ตรงกัน
   - CAR_GROUPS: จับคู่ใบเบิกใน Mockup กับรถ
   - CAR_GROUPS_BY_NAME: ชื่อรถตรงกับหมายเหตุใบเบิกที่ Mockup จัดกลุ่มไว้ (เช่น สายพาน/JAW ของโรงโม่ กงตาก 1)
4. รถที่ยังไม่มีกลุ่ม: code แบบ A<ตัวเลข> (หน่วยงาน/ศูนย์ต้นทุน) = CC ที่เหลือใช้กลุ่มเริ่มต้นของชนิดรถ
ไม่เขียนทับค่าที่มีอยู่แล้ว ฐานข้อมูลว่าง (CI) จะได้แค่ข้อ 1
"""
import re

from django.db import migrations

# (code, name, color, sort_order, is_rental, is_machine)
GROUPS = [
    ('CRP', 'โรงโม่', '#bf812a', 1, False, True),
    ('EXC', 'รถขุด', '#167c6e', 2, False, True),
    ('WLD', 'รถตัก', '#347fbc', 3, False, True),
    ('PMP', 'ปั๊มน้ำ', '#795ab7', 4, False, True),
    ('WTT', 'รถน้ำ', '#2498a9', 5, False, True),
    ('CAR', 'รถยนต์', '#bc535b', 6, False, True),
    ('TRK', 'รถบรรทุก/รถพ่วง', '#8a6d3b', 7, False, True),
    ('DMP', 'รถดั๊มพ์', '#a0522d', 8, False, True),
    ('DRL', 'รถเจาะ', '#4d7c8a', 9, False, True),
    ('BOAT', 'เรือ', '#2f6f9f', 10, False, True),
    ('CNV', 'คอนเวย์เยอร์', '#3e8e63', 11, False, True),
    ('SCL', 'เครื่องชั่ง', '#9a7bb8', 12, False, False),
    ('FAC', 'อาคาร/ท่าเรือ', '#8c8c5a', 13, False, False),
    ('GEN', 'เครื่องปั่นไฟ', '#c9a227', 14, False, True),
    ('FLT', 'รถยก (FLT)', '#7d8f69', 15, False, True),
    ('TOOL', 'เครื่องมือช่าง', '#a87a9a', 16, False, False),
    ('MSC', 'เครื่องจักรอื่น', '#658545', 17, False, True),
    ('CRR', 'โรงโม่ เช่า', '#d4a24c', 18, True, True),
    ('CTR', 'เครื่องจักรเช่า', '#c56934', 19, True, True),
    ('CC', 'ศูนย์ต้นทุนอื่น', '#657c90', 20, False, False),
]

TYPE_DEFAULTS = {
    'cone': 'CRP',
    'feeder': 'CRP',
    'impactor': 'CRP',
    'jaw': 'CRP',
    'Mobile cone': 'CRP',
    'Mobile Jaw': 'CRP',
    'Mobile screen': 'CRP',
    'Screen': 'CRP',
    'Vibrating screen': 'CRP',
    'VSI': 'CRP',
    'Water Screen': 'CRP',
    'ยุ้ง': 'CRP',
    'โรงทราย': 'CRP',
    'โรงบด': 'CRP',
    'ปั๊มน้ำ': 'PMP',
    'แพลำเลียง': 'CNV',
    'สายพานลำเลียง': 'CNV',
    'มอเตอร์ไซด์': 'CAR',
    'รถกระบะ': 'CAR',
    'รถยนต์นั่งส่วนบุคคล': 'CAR',
    'รถเกรด': 'MSC',
    'เครน': 'MSC',
    'รถขุด': 'EXC',
    'รถแทร็กเตอร์': 'EXC',
    'รถเจาะ': 'DRL',
    'รถตัก': 'WLD',
    'รถน้ำ': 'WTT',
    'รถบรรทุก 10 ล้อ': 'TRK',
    'รถบรรทุก 10 ล้อ (หาง)': 'TRK',
    'รถบรรทุก 6 ล้อ': 'TRK',
    'รถบรรทุก จีน': 'TRK',
    'รถบรรทุกน้ำมัน HINO มือสอง (4 ล้อเล็ก)': 'TRK',
    'ระบบโครงสร้าง': 'FAC',
    'ระบบไฟฟ้า': 'CC',
    'เรือยนต์': 'BOAT',
    'เครื่องปั่นไฟ': 'GEN',
}

# (BaseCar.id, BaseCar.code, กลุ่ม) จาก Mockup
CAR_GROUPS = [
    (357, 'MT45', 'CAR'), (115, 'TT2', 'CAR'), (159, 'MT36', 'TRK'), (358, 'MT43', 'CAR'),
    (359, 'MT44', 'WTT'), (257, 'A2', 'CC'), (162, 'MT39', 'CAR'), (196, 'C2', 'EXC'),
    (154, 'MT31', 'TRK'), (231, 'RT3', 'TRK'), (171, 'M10', 'EXC'), (163, 'M2', 'EXC'),
    (174, 'M13', 'EXC'), (117, 'TT4', 'TRK'), (150, 'MT26', 'TRK'), (149, 'MT25', 'WTT'),
    (118, 'TT5', 'TRK'), (212, 'C18', 'EXC'), (169, 'M8', 'DRL'), (136, 'MT11', 'TRK'),
    (180, 'M19', 'EXC'), (178, 'M17', 'DMP'), (232, 'RT4', 'TRK'), (31, 'FM20', 'CRP'),
    (179, 'M18', 'DMP'), (173, 'M12', 'WLD'), (158, 'MT35', 'CAR'), (156, 'MT33', 'CAR'),
    (356, 'M20', 'EXC'), (273, 'A18', 'CC'), (151, 'MT27', 'TRK'), (124, 'T5', 'WTT'),
    (354, 'MT42', 'CAR'), (392, 'T45', 'DRL'), (65, 'ST9', 'TRK'), (161, 'MT38', 'CAR'),
    (155, 'MT32', 'CAR'), (355, 'M22', 'WTT'), (364, 'M25', 'WLD'), (365, 'M26', 'DRL'),
    (366, 'M27', 'EXC'), (64, 'ST8', 'TRK'), (175, 'M14', 'EXC'), (123, 'T4', 'EXC'),
    (376, 'M28', 'DMP'), (452, 'MT47', 'CAR'), (23, 'FM13', 'CRR'), (33, 'FM22', 'CRP'),
    (47, 'FM30', 'CRP'), (187, 'P6', 'EXC'), (133, 'MT8', 'TRK'), (177, 'M16', 'DRL'),
    (135, 'MT10', 'TRK'), (214, 'CT2', 'TRK'), (137, 'MT12', 'WTT'), (94, 'S8', 'EXC'),
    (134, 'MT9', 'TRK'), (304, 'MT41', 'CAR'), (413, 'JM2', 'CRP'), (213, 'CT1', 'TRK'),
    (230, 'RT2', 'TRK'), (183, 'P3', 'EXC'), (146, 'MT21', 'CAR'), (294, 'MT40', 'TRK'),
    (176, 'M15', 'WLD'), (211, 'C17', 'EXC'), (164, 'M3', 'EXC'), (167, 'M6', 'EXC'),
    (201, 'C7', 'DRL'), (48, 'FM31', 'CRP'), (430, 'WPM1', 'PMP'), (432, 'WP1', 'PMP'),
    (431, 'WPM2', 'PMP'), (417, 'TFG1', 'CRP'), (379, 'S38', 'EXC'), (30, 'FM19', 'CRP'),
    (222, 'J2', 'EXC'), (152, 'MT29', 'TRK'), (225, 'J5', 'EXC'), (270, 'A15', 'CC'),
    (309, 'SM5', 'CRP'), (121, 'T2', 'WLD'), (298, 'SM2', 'CRP'), (221, 'J1', 'EXC'),
    (219, 'JT2', 'CAR'), (332, 'JT4', 'FLT'), (226, 'J6', 'EXC'), (223, 'J3', 'WLD'),
    (68, 'ST12', 'TRK'), (335, 'J9', 'WLD'), (297, 'SM1', 'CRP'), (220, 'JT3', 'CAR'),
    (228, 'J8', 'WTT'), (227, 'J7', 'EXC'), (224, 'J4', 'WLD'), (218, 'JT1', 'CAR'),
    (63, 'ST7', 'WTT'), (251, 'NM1', 'CRP'), (78, 'ST22', 'CAR'), (341, 'J10', 'DMP'),
    (342, 'J11', 'DMP'), (148, 'MT23', 'CAR'), (374, 'FM34', 'CRP'), (2, 'FM1', 'CRP'),
    (32, 'FM21', 'CRP'), (11, 'FM5', 'CRP'), (370, 'J01', 'CAR'), (5, 'FM9', 'CRP'),
    (371, 'J02', 'CAR'), (3, 'FM4', 'CRP'), (264, 'A9', 'CC'), (9, 'FM2', 'CRP'),
    (311, 'SM7', 'CRP'), (261, 'A6', 'CC'), (380, 'J12', 'DMP'), (381, 'J13', 'DMP'),
    (382, 'J14', 'DMP'), (262, 'A7', 'CC'), (192, 'PT5', 'CAR'), (189, 'PT2', 'CAR'),
    (191, 'PT4', 'CAR'), (82, 'ST26', 'TRK'), (190, 'PT3', 'WTT'), (233, 'RT5', 'TRK'),
    (350, 'P8', 'WLD'), (52, 'PM1', 'CNV'), (391, 'P15', 'GEN'), (186, 'P7', 'WLD'),
    (54, 'PM3', 'CC'), (269, 'A14', 'TOOL'), (195, 'PT8', 'TRK'), (303, 'PT9', 'TRK'),
    (160, 'MT37', 'CAR'), (185, 'P4', 'EXC'), (347, 'P9', 'EXC'), (58, 'ST2', 'TRK'),
    (113, 'S28', 'MSC'), (333, 'S34', 'EXC'), (111, 'S26', 'EXC'), (106, 'S21', 'EXC'),
    (61, 'ST5', 'TRK'), (104, 'S19', 'TRK'), (109, 'S24', 'MSC'), (140, 'MT15', 'TRK'),
    (95, 'S9', 'WLD'), (108, 'S23', 'WLD'), (181, 'P1', 'WLD'), (92, 'S5', 'EXC'),
    (99, 'S13', 'EXC'), (84, 'ST28', 'TRK'), (105, 'S20', 'TRK'), (71, 'ST15', 'TRK'),
    (98, 'S12', 'WLD'), (90, 'S2', 'WLD'), (107, 'S22', 'MSC'), (112, 'S27', 'TRK'),
    (80, 'ST24', 'TRK'), (305, 'S31', 'TRK'), (85, 'ST30', 'TRK'), (351, 'S33', 'MSC'),
    (306, 'S29', 'TRK'), (96, 'S10', 'WLD'), (353, 'S32', 'MSC'), (67, 'ST11', 'TRK'),
    (325, 'S30', 'TRK'), (87, 'ST32', 'TRK'), (88, 'ST34', 'TRK'), (70, 'ST14', 'TRK'),
    (188, 'PT1', 'TRK'), (246, 'U2', 'MSC'), (166, 'M5', 'EXC'), (184, 'P5', 'EXC'),
    (245, 'U1', 'EXC'), (97, 'S11', 'MSC'), (60, 'ST4', 'TRK'), (340, 'S35', 'EXC'),
    (139, 'MT14', 'TRK'), (138, 'MT13', 'TRK'), (81, 'ST25', 'TRK'), (247, 'U3', 'MSC'),
    (93, 'S7', 'EXC'), (253, 'D3', 'MSC'), (77, 'ST21', 'TRK'), (24, 'FM14', 'CRP'),
    (89, 'S1', 'WLD'), (79, 'ST23', 'TRK'), (25, 'FM15', 'CRP'), (74, 'ST18', 'CTR'),
    (360, 'JM4', 'CRP'), (299, 'SM3', 'CRP'), (62, 'ST6', 'TRK'), (110, 'S25', 'MSC'),
    (248, 'UT1', 'MSC'), (310, 'SM6', 'CRP'), (326, 'T8', 'EXC'), (26, 'FM16', 'CRP'),
    (319, 'SO1', 'CAR'), (301, 'PP5', 'MSC'), (258, 'A3', 'CC'), (260, 'A5', 'CC'),
    (75, 'ST19', 'TRK'), (302, 'PP6', 'MSC'), (83, 'ST27', 'TRK'), (348, 'SO2', 'CAR'),
    (346, 'PP7', 'MSC'), (288, 'PM6', 'CC'), (76, 'ST20', 'TRK'), (259, 'A4', 'CC'),
    (256, 'A1', 'CC'), (194, 'PT7', 'TRK'), (317, 'M21', 'MSC'), (272, 'A17', 'CC'),
    (349, 'SO3', 'CAR'), (205, 'C11', 'WLD'), (271, 'A16', 'CC'), (210, 'C16', 'TRK'),
    (66, 'ST10', 'TRK'), (125, 'T6', 'MSC'), (377, 'S36', 'WLD'), (378, 'S37', 'TRK'),
    (295, 'A33', 'CC'), (339, 'C21', 'EXC'), (338, 'C20', 'EXC'), (300, 'C19', 'EXC'),
    (206, 'C12', 'MSC'), (215, 'CT3', 'TRK'), (207, 'C13', 'MSC'), (477, 'ST36', 'CTR'),
    (329, 'T9', 'TRK'), (165, 'M4', 'EXC'), (100, 'S14', 'WLD'), (331, 'T11', 'TRK'),
    (126, 'T7', 'EXC'), (120, 'T1', 'WLD'), (330, 'T10', 'TRK'), (114, 'TT1', 'MSC'),
    (352, 'ST35', 'TRK'), (116, 'TT3', 'MSC'), (361, 'TT7', 'MSC'), (216, 'CT4', 'WTT'),
    (37, 'FM24', 'CRP'), (39, 'FM26', 'CRP'), (38, 'FM25', 'CRP'), (193, 'PT6', 'CAR'),
    (199, 'C5', 'MSC'), (203, 'C9', 'WLD'), (202, 'C8', 'EXC'), (72, 'ST16', 'CAR'),
    (209, 'C15', 'TRK'), (73, 'ST17', 'CAR'), (217, 'CT5', 'WTT'), (204, 'C10', 'MSC'),
    (145, 'MT20', 'CAR'), (197, 'C3', 'EXC'), (69, 'ST13', 'CAR'), (363, 'C22', 'WLD'),
    (59, 'ST3', 'TRK'), (147, 'MT22', 'TRK'), (168, 'M7', 'MSC'), (362, 'XT1', 'MSC'),
    (375, 'UT2', 'MSC'), (316, 'D6', 'CRP'), (51, 'D2', 'CRP'), (255, 'D5', 'MSC'),
    (254, 'D4', 'MSC'),
]

# (BaseCar.id, BaseCar.code, กลุ่ม) ชื่อรถตรงกับหมายเหตุใบเบิกใน Mockup
CAR_GROUPS_BY_NAME = [
    (172, 'M11', 'EXC'), (393, 'PH1', 'CRP'), (395, 'PJ1', 'CRP'), (396, 'PJ2', 'CRP'),
    (399, 'PC1', 'CRP'), (400, 'PS1', 'CRP'), (401, 'PCV1', 'CRP'), (402, 'PCV2', 'CRP'),
    (403, 'PCV3', 'CRP'), (404, 'PCV4', 'CRP'), (405, 'PCV5', 'CRP'), (406, 'PCV6', 'CRP'),
    (407, 'PCV7', 'CRP'), (409, 'PH3', 'CRP'), (414, 'PJ2-2', 'CAR'), (416, 'THP1', 'CRP'),
    (427, 'TL1', 'CRP'), (428, 'TO1', 'CRP'), (451, 'MT46', 'CAR'), (469, 'MN-K1', 'CC'),
]

UNIT_CODE = re.compile(r"^A\d+$")


def seed(apps, schema_editor):
    Group = apps.get_model("stock", "BaseMachineGroup")
    CarType = apps.get_model("stock", "BaseCarType")
    Car = apps.get_model("stock", "BaseCar")

    groups = {}
    for code, name, color, order, rental, machine in GROUPS:
        groups[code], _ = Group.objects.update_or_create(
            code=code,
            defaults=dict(name=name, color=color, sort_order=order, is_rental=rental, is_machine=machine),
        )

    for car_type in CarType.objects.filter(name__in=TYPE_DEFAULTS, default_machine_group__isnull=True):
        car_type.default_machine_group = groups[TYPE_DEFAULTS[car_type.name]]
        car_type.save(update_fields=["default_machine_group"])

    by_id = {car_id: (code, group) for car_id, code, group in CAR_GROUPS + CAR_GROUPS_BY_NAME}
    for car in Car.objects.filter(id__in=by_id, machine_group__isnull=True):
        code, group = by_id[car.id]
        if (car.code or "").strip().upper() == code.strip().upper():
            car.machine_group = groups[group]
            car.save(update_fields=["machine_group"])

    for car in Car.objects.filter(machine_group__isnull=True).select_related("car_type"):
        if UNIT_CODE.match((car.code or "").strip().upper()):
            car.machine_group = groups["CC"]
        elif car.car_type and car.car_type.default_machine_group_id:
            car.machine_group_id = car.car_type.default_machine_group_id
        else:
            continue
        car.save(update_fields=["machine_group"])


class Migration(migrations.Migration):
    dependencies = [
        ("stock", "0174_machine_group"),
    ]

    operations = [
        migrations.RunPython(seed, migrations.RunPython.noop),
    ]
