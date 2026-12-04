# PO ฉบับแก้ไขตามใบเปรียบเทียบราคา Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** ใบสั่งซื้อฉบับแก้ไขที่มาจากใบเปรียบเทียบราคา ดึงข้อมูลจาก CP ได้ด้วยปุ่มเดียว และอนุมัติตาม CP อัตโนมัติเมื่อตรงกันทุกบรรทัด โดยไม่มีทางอนุมัติก่อน CP

**Architecture:** helper ใหม่รวมไว้ใน `stock/po_follow_cp.py` (import แค่ models) แล้ว `views.py` เรียกใช้ใน `editPOItem`, `printCPApprove`, `showComparePricePO`, `printComparePricePO`, `requestCPReApprove` และ view ใหม่ `pullPOFromComparisonPrice` สถานะรอ CP ใช้ field ใหม่ `PurchaseOrder.is_wait_cp` คู่กับ `is_draft=True` เพื่อให้ทุก query ของผู้อนุมัติ (กรอง `is_draft=False` อยู่แล้ว) ไม่เห็นใบที่รอ

**Tech Stack:** Django 4.2, Python 3.9, MySQL 8 (เทสต์รันบน MySQL จริง), templates Bootstrap 4 + jQuery

**Spec:** `docs/superpowers/specs/2026-12-02-po-pull-from-cp-design.md`

## Global Constraints

- รันทุกคำสั่งด้วย `PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe manage.py ...` (repo มี `.venv/` ไม่ใช่ `venv/`)
- เทสต์: `... manage.py test <label> --keepdb --noinput` บน MySQL docker `djangostock-mysql` พอร์ต 13307
- คอมเมนต์และข้อความผู้ใช้เป็นภาษาไทย
- "CP อนุมัติครบ" = `examiner_status_id == 2` และ `approver_status_id == 2` และ (ถ้า `is_special_approve_cm`) `special_approver_status_id == 2`, `is_cancel == False`, `is_draft == False`
- "ตรงกัน" = distributor, vat_type, ยอด 6 ช่อง (`total_price, discount, total_after_discount, freight, vat, amount`, ค่าว่าง = 0) และ multiset รายการ `(item_id, quantity, unit_id, unit_price, discount, price)`; ไม่สนลำดับ ไม่เทียบ description
- ดึงข้อมูลคงไว้: `due_receive_update, po_type, delivery, note, shipping`, RateDistributor, สถานะ PO
- เทสต์ใหม่อยู่ไฟล์ `stock/tests_po_follow_cp.py` เท่านั้น (คลาสใหม่ห้ามใส่ใน `stock/tests.py` เพราะ AUTO_INCREMENT ทำให้ `CreatePOFromComparisonPriceTestCase` พัง)
- migration ต้องรันบน MySQL ว่างได้ และ `makemigrations --check` ต้องสะอาด
- git: add ทีละไฟล์ ห้าม `git add -A`/`.`; อย่า commit `djangostock/settings.py`, `runtime.txt`, `.superpowers/`
- commit message ลงท้าย `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`

## Review Focus

- CP ถูกแก้อีกครั้งระหว่าง PO รอ (re-approve CP ซ้ำ) → ตอน CP อนุมัติ ต้องเทียบใหม่ ไม่ตรงห้ามอนุมัติ PO (Task 4 test `test_cp_changed_after_wait_does_not_auto_approve`)
- CP ยอดเกิน 200,000: อนุมัติขั้นผู้อนุมัติปกติแล้วยังห้ามปล่อย PO จนกว่าขั้นพิเศษผ่าน (Task 4 test `test_special_cp_waits_for_special_step`)
- ทศนิยม: PO เก็บ `discount` เป็นค่าว่าง/None ขณะที่ CP เป็น 0 ต้องถือว่าตรง (Task 2 test `test_none_discount_equals_zero`)
- PO ที่รอ CP ต้องไม่โผล่ใน `viewPOApprove` และ `editPOApprove` POST อนุมัติไม่ได้ (Task 3 test `test_waiting_po_hidden_from_approver`)
- ผู้จัดทำแก้/บันทึกแบบร่าง PO ที่กำลังรอ → หลุดสถานะรอ (Task 3 test `test_save_draft_clears_wait`)

---

### Task 0: Branch และ commit งานช่องผู้อนุมัติที่ทำไว้

**Files:** (มีอยู่แล้ว ยังไม่ commit) `stock/views.py`, `stock/tests_po_approver_user_permission.py`, `stock/tests_edit_po_item_lock.py`, spec และ plan นี้

- [ ] **Step 1:** `git switch -c feat/po-follow-cp` แล้ว `git status --short` ต้องเห็นเฉพาะไฟล์ข้างบน + `docs/superpowers/...`
- [ ] **Step 2:** `... manage.py test stock.tests_po_approver_user_permission stock.tests_edit_po_item_lock --keepdb --noinput` → OK
- [ ] **Step 3:** commit ทีละไฟล์: `feat(po): แก้ผู้อนุมัติได้ในใบสั่งซื้อฉบับแก้ไขที่มาจากใบเปรียบเทียบราคา` และอีก commit `docs: spec และแผน PO ฉบับแก้ไขตามใบเปรียบเทียบราคา`

### Task 1: ผู้อนุมัติพิเศษ (CASCP) + field `is_wait_cp` + migrations

**Files:**
- Create: `stock/po_follow_cp.py`, `stock/tests_po_follow_cp.py`
- Create: `stock/migrations/0173_purchaseorder_is_wait_cp.py` (makemigrations), `stock/migrations/0174_backfill_special_and_po_approver.py`
- Modify: `stock/models.py:1576` (PurchaseOrder), `stock/views.py` (`cp_special_approver_users` ~2239 ย้ายไป helper, `printComparePricePO` ~5037, `requestCPReApprove` ~4316)

**Interfaces:**
- Produces (`stock/po_follow_cp.py`):
  - `cp_special_approver_users(cp) -> QuerySet[User]` (ย้ายมาจาก views ตัวเดิมทุกบรรทัด; views import กลับด้วยชื่อเดิม)
  - `sole_special_approver(cp) -> Optional[User]` คนเดียว → user, อื่นๆ → None
  - `backfill_special_and_po_approver(ComparisonPrice, PurchaseOrder, User, PositionBasePermission) -> tuple[int, int]` รับ model class (ใช้ได้ทั้ง model จริงและ historical model ใน migration) คืน (จำนวน CP, จำนวน PO ที่เติม)
- Produces: `PurchaseOrder.is_wait_cp = models.BooleanField(default=False)` คอมเมนต์ `#ฉบับแก้ไขที่ตรงกับใบเปรียบเทียบ รอใบเปรียบเทียบอนุมัติแล้วอนุมัติตามอัตโนมัติ`

- [ ] **Step 1: เขียนเทสต์ใน `tests_po_follow_cp.py`** คลาส `SpecialApproverTestCase` (setUp แบบ `tests_edit_po_item_lock.py` + BasePermission codename `CASCP`, position ผูกบริษัท):
  - `test_sole_special_approver_one_holder` → `sole_special_approver(cp) == president`
  - `test_sole_special_approver_two_holders_none` → None
  - `test_save_special_cp_sets_special_approver` → POST `printComparePricePO` ให้ใบเป็นยอดเกิน (ใช้ pattern จาก `stock/tests_cp_save_draft.py`) แล้ว `cp.special_approver_user == president`
  - `test_request_cp_re_approve_keeps_special_approver` → POST `requestCPReApprove` ใบยอดเกินที่อนุมัติแล้ว → `special_approver_user == president`, `special_approver_status_id == 1`
  - `test_backfill_fills_cp_and_po` → CP ยอดเกินรอพิเศษชื่อว่าง + PO จาก CP นั้นรออนุมัติ approver ว่าง + PO จาก CP ปกติ approver ว่าง (cp.approver_user = A) → คืน `(1, 2)`, PO แรกได้ president, PO สองได้ A; CP ยกเลิกไม่ถูกแตะ
- [ ] **Step 2:** รัน `... test stock.tests_po_follow_cp --keepdb --noinput` → FAIL (ImportError)
- [ ] **Step 3:** สร้าง `po_follow_cp.py` ตาม Interfaces; ใน `printComparePricePO` กิ่ง `isSpecialCP` ใส่ `if not f_cp.special_approver_user_id: f_cp.special_approver_user = sole_special_approver(f_cp)`; ใน `requestCPReApprove` กิ่ง `is_special_approve_cm` เปลี่ยน `= None` เป็น `= sole_special_approver(cp)` (กิ่ง else คงเดิม)
- [ ] **Step 4:** เพิ่ม field → `makemigrations stock -n purchaseorder_is_wait_cp`; เขียน 0174 เป็น `RunPython(forward, migrations.RunPython.noop)` โดย `forward` เรียก `backfill_special_and_po_approver(apps.get_model(...) x4)` (dependencies: 0173)
- [ ] **Step 5:** รันเทสต์ Task 1 → PASS; `... makemigrations --check --dry-run` → "No changes detected"
- [ ] **Step 6:** commit `feat(cp): ล็อกผู้อนุมัติพิเศษจากสิทธิ CASCP และเติมย้อนหลัง`

### Task 2: ตรวจว่า PO ตรงกับ CP และ CP อนุมัติครบ

**Files:** Modify `stock/po_follow_cp.py`, Test `stock/tests_po_follow_cp.py`

**Interfaces:**
- Produces:
  - `selected_cpd(cp) -> Optional[ComparisonPriceDistributor]` (`cp=cp, distributor=cp.select_bidder`; ไม่เจอ/ซ้ำ → None)
  - `cp_fully_approved(cp) -> bool` ตาม Global Constraints
  - `cp_final_approver(cp) -> Optional[User]` = `special_approver_user` ถ้า `is_special_approve_cm` ไม่งั้น `approver_user`
  - `po_matches_cp(po, cp) -> bool` ตาม Global Constraints (ไม่มี cpd → False)

- [ ] **Step 1: เทสต์** คลาส `MatchTestCase`: PO สร้างด้วย `copy_cp_price_and_items_to_po` จาก CP ที่มี 2 รายการ
  - `test_copied_po_matches` True
  - `test_one_line_price_differs` (แก้ `price` แถวเดียว) False
  - `test_extra_line` False · `test_other_distributor` False · `test_other_vat_type` False
  - `test_line_order_ignored` (ลบแล้วสร้างใหม่สลับลำดับ) True
  - `test_none_discount_equals_zero` (PO `discount=None`, cpd `discount=0`) True
  - `test_cp_fully_approved_special` (ยอดเกิน: special_approver_status 1 → False, 2 → True) · `test_cp_draft_not_approved` False
- [ ] **Step 2:** รัน → FAIL
- [ ] **Step 3:** implement; เทียบ Decimal หลัง `or Decimal('0')`, รายการด้วย `collections.Counter` ของ tuple
- [ ] **Step 4:** รัน → PASS
- [ ] **Step 5:** commit `feat(po): ตรวจใบสั่งซื้อตรงกับใบเปรียบเทียบราคา`

### Task 3: ส่งอนุมัติ PO ฉบับแก้ไขจาก CP ตามตาราง D (`editPOItem`)

**Files:** Modify `stock/views.py` (`editPOItem` ~3700-3760, ส่ง context), `stock/templates/purchaseOrderItem/editPOItem.html` (badge/ข้อความ), Test `stock/tests_po_follow_cp.py`

**Interfaces:**
- Consumes: Task 2 ทั้งหมด, `PurchaseOrder.is_wait_cp`
- Produces: `submit_po_follow_cp(po, cp) -> str` ใน `po_follow_cp.py` คืนหนึ่งใน `'approved' | 'sent' | 'wait' | 'blocked_mismatch' | 'blocked_cp'` และตั้งฟิลด์บน `po` (ไม่ save) ตามตาราง:
  - CP ยกเลิกหรือขั้นใด status 3 → `'blocked_cp'`
  - CP อนุมัติครบ + ตรง → `approver_status_id=2`, `approver_user=cp_final_approver(cp)`, `approver_update=timezone.now()`, `is_draft=False`, `is_wait_cp=False` → `'approved'`
  - CP อนุมัติครบ + ไม่ตรง → `is_draft=False`, `is_wait_cp=False` → `'sent'`
  - CP ยังไม่ครบ + ตรง → `is_draft=True`, `is_wait_cp=True` → `'wait'`
  - CP ยังไม่ครบ + ไม่ตรง → `'blocked_mismatch'`
- context ใหม่ใน `editPOItem`: `cpNotApproved` (bool, PO มาจาก CP และ `not cp_fully_approved`), `cpMismatch` (bool, PO ฉบับแก้ไขจาก CP และ `not po_matches_cp`) → alert "ราคา/รายการไม่ตรงกับใบเปรียบเทียบราคา กรุณาดึงข้อมูลใหม่ หรือส่งให้ผู้อนุมัติพิจารณา"

- [ ] **Step 1: เทสต์** คลาส `SubmitFollowCPTestCase` (PO ฉบับแก้ไขจาก CP, POST `editPOItem` ปุ่มส่งอนุมัติ ใช้ post_data แบบ `tests_edit_po_item_lock.py:376`):
  - `test_cp_approved_and_match_auto_approves` → status 2, approver_user = CP approver, not draft
  - `test_cp_approved_mismatch_sent_to_approver` → status 1, `is_draft False`
  - `test_cp_pending_and_match_waits` → `is_wait_cp True`, `is_draft True`, status 1
  - `test_cp_pending_mismatch_blocked` → 200 + ข้อความ "ไม่ตรงกับใบเปรียบเทียบ", DB ไม่เปลี่ยน
  - `test_cp_rejected_blocked` → 200, DB ไม่เปลี่ยน
  - `test_save_draft_clears_wait` → PO ที่ `is_wait_cp=True` บันทึกแบบร่าง → `is_wait_cp False`
  - `test_waiting_po_hidden_from_approver` → GET `viewPOApprove` ไม่มี ref_no; POST `editPOApprove` สถานะอนุมัติ → status ยัง 1
  - `test_new_po_from_cp_unchanged` → PO ไม่ใช่ฉบับแก้ไข ยังอนุมัติอัตโนมัติผ่าน `auto_approve_po_from_cp` เดิม
- [ ] **Step 2:** รัน → FAIL
- [ ] **Step 3:** ใน `editPOItem` หลัง validate ผ่าน และ `not isDraft and inReApprove and po_data.cp_id`: เรียก `submit_po_follow_cp(price, po_data.cp)`; `blocked_*` → `messages.error` ข้อความตามสเปก แล้ว render หน้าเดิม (ไม่ save อะไร); ผลอื่นบันทึกต่อตามทางเดิม ระวังบรรทัด `price.is_draft = isDraft` ต้องไม่ทับค่าที่ helper ตั้ง (`'wait'` ต้องเป็น draft); บันทึกแบบร่างตั้ง `price.is_wait_cp = False`; เพิ่ม `cpNotApproved` ใน context และใน template แสดง alert "ใบเปรียบเทียบราคา {{po.cp.ref_no}} ยังไม่อนุมัติ" และ badge "รอใบเปรียบเทียบอนุมัติ" เมื่อ `po.is_wait_cp`
- [ ] **Step 4:** รัน Task 3 + `stock.tests_edit_po_item_lock stock.tests_po_save_draft stock.tests_create_po_auto_approve` → PASS
- [ ] **Step 5:** commit `feat(po): ใบสั่งซื้อฉบับแก้ไขจาก CP ส่งอนุมัติตามสถานะใบเปรียบเทียบ`

### Task 4: CP เปลี่ยนสถานะแล้วปล่อย/คืน PO ที่รอ (ตาราง E)

**Files:** Modify `stock/po_follow_cp.py`, `stock/views.py` (`printCPApprove` POST ~5532-5557, `showComparePricePO` ยกเลิก ~5145, `printComparePricePO` ถ้าตั้ง `is_cancel=False`/re-approve ไม่ต้องแตะ), Test

**Interfaces:**
- Consumes: Task 2, `is_wait_cp`
- Produces: `settle_waiting_pos(cp) -> int` คืนจำนวน PO ที่เปลี่ยน; เรียกหลัง `obj.save()` ใน `printCPApprove` และหลังยกเลิก CP:
  - CP อนุมัติครบ + `po_matches_cp` → อนุมัติตามแถว `'approved'` ของ Task 3 แล้ว save
  - CP อนุมัติครบแต่ไม่ตรง / CP ยกเลิก / ขั้นใด status 3 → `is_wait_cp=False` (คง draft) แล้ว save
  - CP ยังไม่ครบ → ไม่แตะ

- [ ] **Step 1: เทสต์** คลาส `SettleWaitingTestCase` (PO รออยู่ แล้ว POST `printCPApprove` ด้วย user ผู้อนุมัติ/ผู้อนุมัติพิเศษ ดู pattern `stock/tests_cp_print_approver2.py`):
  - `test_cp_final_approve_releases_po` → PO status 2, approver_user = ผู้กดอนุมัติ CP, `is_wait_cp False`, `is_draft False`
  - `test_special_cp_waits_for_special_step` → อนุมัติขั้นปกติแล้ว PO ยังรอ; ขั้นพิเศษแล้ว PO อนุมัติ
  - `test_cp_rejected_returns_po_to_draft` → `is_wait_cp False`, `is_draft True`, status 1
  - `test_cp_cancelled_returns_po_to_draft` (POST `showComparePricePO` `btnformCancelCP`)
  - `test_cp_changed_after_wait_does_not_auto_approve` (แก้ราคา cpd หลัง PO รอ แล้วอนุมัติ CP) → PO status 1, draft, `is_wait_cp False`
- [ ] **Step 2:** รัน → FAIL
- [ ] **Step 3:** implement + เรียกใช้ทั้งสองจุด
- [ ] **Step 4:** รัน Task 4 + `stock.tests_cp_print_approver2 stock.tests_cp_po_edit_authz` → PASS
- [ ] **Step 5:** commit `feat(po): อนุมัติใบสั่งซื้อที่รอตามใบเปรียบเทียบราคา`

### Task 5: ปุ่มดึงข้อมูลจาก CP

**Files:** Modify `stock/views.py` (view ใหม่ใกล้ `requestPOReApprove` ~3625), `djangostock/urls.py:121` (บรรทัดถัดไป), `stock/templates/purchaseOrderItem/editPOItem.html` (ปุ่ม + form POST + confirm), Test

**Interfaces:**
- Consumes: `selected_cpd`, `copy_cp_price_and_items_to_po(po, cp)` (views ~5212 — ยังสร้างรายการเพิ่มจึงต้องลบรายการเดิมก่อน)
- Produces: `pullPOFromComparisonPrice(request, po_id)` `@login_required` `@require_http_methods(["POST"])` URL `path('purchaseOrder/pullFromComparison/<int:po_id>', views.pullPOFromComparisonPrice, name="pullPOFromComparisonPrice")`; context `canPullFromCP` = `po_data.cp_id and inReApprove and not po_data.cp.is_cancel`

- [ ] **Step 1: เทสต์** คลาส `PullFromCPTestCase`:
  - `test_pull_copies_cp_data` → รายการ/ยอด/distributor/credit/vat_type/address_company/approver_user ตรง CP ใหม่, จำนวนแถว = แถว CP (ไม่ซ้อนของเดิม)
  - `test_pull_keeps_po_only_fields` → `due_receive_update, po_type, delivery, note, shipping`, approver_status, is_re_approve ไม่เปลี่ยน
  - `test_pull_while_cp_pending_allowed` → 302 และข้อมูลเปลี่ยน
  - `test_pull_special_cp_uses_special_approver`
  - ปฏิเสธ 403: `test_get_not_allowed` (405), `test_not_owner`, `test_not_re_approve`, `test_po_not_from_cp`, `test_cp_cancelled`
  - `test_cp_without_selected_bidder` → redirect + ข้อความ error, DB ไม่เปลี่ยน
  - `test_pull_button_shown_only_on_re_approve` (GET editPOItem: มี/ไม่มี `pullPOFromComparisonPrice` URL ใน HTML)
- [ ] **Step 2:** รัน → FAIL
- [ ] **Step 3:** implement ใน `transaction.atomic()` + `select_for_update`; ลบ `PurchaseOrderItem` ของ PO แล้วเรียก `copy_cp_price_and_items_to_po`; ตั้งหัวใบจาก cpd/cp; `messages.success`; redirect `editPOItem` (`isFromPR='False', isReApprove='True'`); ปุ่มใช้ `onsubmit="return confirm('ดึงข้อมูลจากใบเปรียบเทียบราคามาแทนที่ ราคา รายการสินค้า และผู้จำหน่าย ? ข้อมูลที่ยังไม่บันทึกในหน้านี้จะหายไป')"` และต้องเป็น form แยก ไม่ซ้อนใน form หลักของหน้า
- [ ] **Step 4:** รัน → PASS
- [ ] **Step 5:** commit `feat(po): ปุ่มดึงข้อมูลจากใบเปรียบเทียบราคาในใบสั่งซื้อฉบับแก้ไข`

### Task 6: เตือนตอนยกเลิก CP และ badge ในรายการ PO

**Files:** Modify `stock/views.py` (`showComparePricePO` context, `viewPO` ~3132 ถ้าต้องใช้), `stock/templates/comparePricePO/` (modal ยกเลิก CP), `stock/templates/purchaseOrder/viewPO.html`, `stock/templates/purchaseOrder/showPO.html`, Test

**Interfaces:** Produces context `activePOs` ใน `showComparePricePO` = `PurchaseOrder.objects.filter(cp=cp, is_cancel=False)`

- [ ] **Step 1: เทสต์** `test_cancel_cp_modal_lists_active_po` (HTML มี ref_no ของ PO และข้อความเตือน), `test_view_po_shows_wait_badge` (HTML viewPO แท็บแบบร่างมี "รอใบเปรียบเทียบอนุมัติ")
- [ ] **Step 2:** รัน → FAIL
- [ ] **Step 3:** implement (หา modal ยกเลิก CP ด้วย Grep `btnformCancelCP` ใน templates)
- [ ] **Step 4:** รัน → PASS
- [ ] **Step 5:** commit `feat(cp): เตือนใบสั่งซื้อที่ยังใช้งานตอนยกเลิกใบเปรียบเทียบ และ badge รอใบเปรียบเทียบ`

### Task 7: ตรวจทั้งระบบ

- [ ] **Step 1:** `... manage.py test stock --keepdb --noinput` → OK (รัน background, ~นาน)
- [ ] **Step 2:** `... manage.py makemigrations --check --dry-run` → No changes; `... manage.py check` → ไม่มี error ใหม่
- [ ] **Step 3:** ลองบน server :8001: ขอเปลี่ยนแปลง CP + PO, กดดึงข้อมูล, ส่งอนุมัติ → badge รอ; อนุมัติ CP → PO อนุมัติ
- [ ] **Step 4:** migrate ฐาน dev (`... manage.py migrate`) แล้วรายงานจำนวน CP/PO ที่ backfill เติม
