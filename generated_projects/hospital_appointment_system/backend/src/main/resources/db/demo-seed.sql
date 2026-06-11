-- Demo data for runtime manual acceptance.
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
   '2026-06-11', '09:00:00', '09:15:00', 0, 30.00, 1, 1, 0);
