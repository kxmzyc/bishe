from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from bishe_factory.backend_scaffold import GENERATED_DIR
from bishe_factory.config import ROOT_DIR


TAKEOUT_SEED = """-- Demo data for runtime manual acceptance.
INSERT IGNORE INTO sys_user
  (id, username, password_hash, real_name, nickname, phone, email, gender, user_role, user_status, is_deleted)
VALUES
  (900001, 'demo_customer', 'demo-password-hash', 'Demo Customer', 'Customer', '13900000001', 'customer@example.com', 0, 1, 1, 0),
  (900002, 'demo_merchant', 'demo-password-hash', 'Demo Merchant', 'Merchant', '13900000002', 'merchant@example.com', 0, 2, 1, 0);

INSERT IGNORE INTO user_address
  (id, user_id, receiver_name, receiver_phone, province, city, district, detail_address, is_default, address_tag, is_deleted)
VALUES
  (900001, 900001, 'Demo Customer', '13900000001', 'Guangdong', 'Guangzhou', 'Tianhe', 'Demo Road 1', 1, 'Home', 0);

INSERT IGNORE INTO shop
  (id, owner_user_id, shop_name, shop_notice, contact_phone, province, city, district, detail_address,
   longitude, latitude, business_start_time, business_end_time, minimum_order_amount, delivery_fee,
   average_score, monthly_sales, shop_status, is_deleted)
VALUES
  (900001, 900002, 'Demo Noodle Shop', 'Open for demo orders', '13900000002', 'Guangdong', 'Guangzhou',
   'Tianhe', 'Demo Food Street 88', 113.330000, 23.130000, '09:00:00', '22:00:00',
   0.00, 3.00, 4.80, 128, 1, 0);

INSERT IGNORE INTO dish_category
  (id, shop_id, category_name, sort_order, category_status, is_deleted)
VALUES
  (900001, 900001, 'Staple Food', 1, 1, 0);

INSERT IGNORE INTO dish
  (id, shop_id, category_id, dish_name, dish_description, price, original_price, stock_quantity,
   sales_count, packing_fee, taste_tag, sort_order, dish_status, is_deleted)
VALUES
  (900001, 900001, 900001, 'Demo Beef Noodles', 'Seeded dish for CRUD and checkout demo',
   18.00, 20.00, 99, 32, 1.00, 'hot', 1, 1, 0);

INSERT IGNORE INTO shopping_cart
  (id, user_id, shop_id, dish_id, quantity, selected, remark, is_deleted)
VALUES
  (900001, 900001, 900001, 900001, 2, 1, 'demo checkout item', 0);

INSERT IGNORE INTO order_info
  (id, order_no, user_id, shop_id, address_id, receiver_name, receiver_phone, receiver_address,
   order_status, pay_status, delivery_type, dish_amount, packing_amount, delivery_fee,
   discount_amount, total_amount, paid_amount, is_deleted)
VALUES
  (900001, 'DEMO202606100001', 900001, 900001, 900001, 'Demo Customer', '13900000001',
   'Guangdong Guangzhou Tianhe Demo Road 1', 20, 1, 1, 36.00, 2.00, 3.00, 0.00, 41.00, 41.00, 0);
"""


HOSPITAL_SEED = """-- Demo data for runtime manual acceptance.
INSERT IGNORE INTO sys_user
  (id, username, password, real_name, phone, email, role_type, gender, status, is_deleted)
VALUES
  (900001, 'demo_admin', 'demo-password', 'Demo Admin', '13800000001', 'admin@example.com', 1, 0, 1, 0),
  (900002, 'demo_doctor', 'demo-password', 'Demo Doctor', '13800000002', 'doctor@example.com', 2, 1, 1, 0),
  (900003, 'demo_patient', 'demo-password', 'Demo Patient', '13800000003', 'patient@example.com', 3, 2, 1, 0);

INSERT IGNORE INTO patient
  (id, user_id, patient_no, name, gender, birth_date, id_card, phone, address, emergency_contact, emergency_phone, is_deleted)
VALUES
  (900001, 900003, 'P-DEMO-001', 'Demo Patient', 2, '1998-01-01', '440100199801010001',
   '13800000003', 'Demo Patient Address', 'Demo Contact', '13800000004', 0);

INSERT IGNORE INTO department
  (id, parent_id, dept_code, dept_name, dept_level, location, telephone, sort_order, status, description, is_deleted)
VALUES
  (900001, NULL, 'CARD-DEMO', 'Cardiology Demo', 1, 'Outpatient 3F', '020-10000000', 1, 1, 'Seeded department', 0);

INSERT IGNORE INTO doctor
  (id, user_id, department_id, doctor_no, name, gender, title, specialty, introduction,
   consultation_fee, working_years, status, is_deleted)
VALUES
  (900001, 900002, 900001, 'D-DEMO-001', 'Demo Doctor', 1, 'Chief Physician',
   'Cardiology', 'Seeded doctor for schedule and appointment demo', 30.00, 12, 1, 0);

INSERT IGNORE INTO doctor_schedule
  (id, doctor_id, department_id, work_date, period_type, start_time, end_time, total_quota,
   remaining_quota, room_no, schedule_status, remark, is_deleted)
VALUES
  (900001, 900001, 900001, '2026-06-11', 1, '09:00:00', '12:00:00',
   20, 19, 'A301', 1, 'demo schedule', 0);

INSERT IGNORE INTO schedule_slot
  (id, schedule_id, slot_no, start_time, end_time, quota, booked_count, slot_status, is_deleted)
VALUES
  (900001, 900001, 1, '09:00:00', '09:15:00', 1, 1, 2, 0),
  (900002, 900001, 2, '09:15:00', '09:30:00', 1, 0, 1, 0);

INSERT IGNORE INTO appointment
  (id, appointment_no, patient_id, doctor_id, department_id, schedule_id, slot_id,
   visit_date, visit_start_time, visit_end_time, queue_no, fee_amount, pay_status,
   appointment_status, is_deleted)
VALUES
  (900001, 'APPT202606100001', 900001, 900001, 900001, 900001, 900001,
   '2026-06-11', '09:00:00', '09:15:00', 1, 30.00, 1, 1, 0);
"""


SEEDS = {
    "takeout_order_system": TAKEOUT_SEED,
    "hospital_appointment_system": HOSPITAL_SEED,
}


def now_ms() -> int:
    return int(time.time() * 1000)


def rel(path: Path) -> str:
    return str(path.relative_to(ROOT_DIR)) if path.is_relative_to(ROOT_DIR) else str(path)


def read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def write_seed(slug: str, sql: str) -> dict[str, Any]:
    project_dir = GENERATED_DIR / slug
    result: dict[str, Any] = {
        "project_slug": slug,
        "started_at": now_ms(),
        "status": "running",
    }
    try:
        db_dir = project_dir / "backend/src/main/resources/db"
        db_dir.mkdir(parents=True, exist_ok=True)
        seed_path = db_dir / "demo-seed.sql"
        before = seed_path.read_text(encoding="utf-8-sig") if seed_path.exists() else ""
        changed = before != sql
        if changed:
            seed_path.write_text(sql, encoding="utf-8")
        result.update({"status": "success", "path": rel(seed_path), "changed": changed})
        return result
    except Exception as exc:  # noqa: BLE001 - batch seed patch must continue.
        result.update({"status": "exception", "error": repr(exc)})
        return result
    finally:
        result["finished_at"] = now_ms()
        build_log_path = project_dir / "build_log.json"
        build_log = read_json(build_log_path)
        build_log["demo_seed_patch"] = result
        write_json(build_log_path, build_log)


def main() -> int:
    report: dict[str, Any] = {
        "started_at": now_ms(),
        "projects": {},
    }
    for slug, sql in SEEDS.items():
        result = write_seed(slug, sql)
        report["projects"][slug] = result
        print(f"[demo-seed] {slug}: {result['status']}", flush=True)
    statuses = [item["status"] for item in report["projects"].values()]
    report["finished_at"] = now_ms()
    report["success"] = sum(1 for status in statuses if status == "success")
    report["failed"] = len(statuses) - report["success"]
    write_json(GENERATED_DIR / "demo_seed_patch_summary.json", report)
    return 0 if report["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
