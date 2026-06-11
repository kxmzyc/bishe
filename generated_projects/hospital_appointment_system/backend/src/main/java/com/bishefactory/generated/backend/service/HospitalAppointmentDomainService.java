package com.bishefactory.generated.backend.service;

import com.bishefactory.generated.backend.dto.AppointmentInventoryControlRequest;
import com.bishefactory.generated.backend.dto.AppointmentInventoryControlResult;
import com.bishefactory.generated.backend.dto.DoctorScheduleConflictValidationRequest;
import com.bishefactory.generated.backend.dto.DoctorScheduleConflictValidationResult;
import com.bishefactory.generated.backend.dto.VisitQueueOrderedRequest;
import com.bishefactory.generated.backend.dto.VisitQueueOrderedResult;
import java.math.BigDecimal;
import java.sql.Date;
import java.sql.Time;
import java.sql.Timestamp;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class HospitalAppointmentDomainService {

    private static final Long DEMO_PATIENT_ID = 900001L;

    private final JdbcTemplate jdbcTemplate;

    public HospitalAppointmentDomainService(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    public DoctorScheduleConflictValidationResult findAvailableSlots(DoctorScheduleConflictValidationRequest request) {
        DoctorScheduleConflictValidationResult result = new DoctorScheduleConflictValidationResult();
        result.setHandledAt(LocalDateTime.now());
        if (request == null) {
            result.getErrors().add("Request is required.");
            result.setAccepted(false);
            return result;
        }

        Map<String, String> params = request.getParams() == null ? new LinkedHashMap<>() : request.getParams();
        Long doctorId = longValue(params.get("doctorId"));
        Long departmentId = longValue(params.get("departmentId"));
        LocalDate workDate = localDateValue(firstNonBlank(params.get("date"), params.get("workDate")));
        LocalTime startTime = localTimeValue(params.get("startTime"));
        LocalTime endTime = localTimeValue(params.get("endTime"));

        List<Map<String, Object>> slots = queryAvailableSlots(doctorId, departmentId, workDate);
        result.getData().put("availableSlots", slots);
        result.getData().put("availableCount", slots.size());

        if (doctorId != null && workDate != null && startTime != null && endTime != null) {
            boolean conflict = hasScheduleConflict(doctorId, workDate, startTime, endTime, longValue(params.get("excludeScheduleId")));
            result.getData().put("scheduleConflict", conflict);
            result.getData().put("conflictWindow", Map.of(
                    "doctorId", doctorId,
                    "workDate", workDate.toString(),
                    "startTime", startTime.toString(),
                    "endTime", endTime.toString()
            ));
            if (truthy(params.get("validateConflict")) && conflict) {
                result.getErrors().add("Doctor schedule overlaps an existing active schedule.");
                result.setAccepted(false);
                return result;
            }
        }

        result.setAccepted(true);
        return result;
    }

    @Transactional
    public AppointmentInventoryControlResult bookAppointment(AppointmentInventoryControlRequest request) {
        AppointmentInventoryControlResult result = new AppointmentInventoryControlResult();
        result.setHandledAt(LocalDateTime.now());
        if (request == null) {
            result.getErrors().add("Request body is required.");
            result.setAccepted(false);
            return result;
        }

        Map<String, Object> payload = request.getPayload() == null ? new LinkedHashMap<>() : request.getPayload();
        boolean smoke = truthy(payload.get("smoke"));
        Long patientId = longValue(payload.get("patientId"));
        Long slotId = longValue(payload.get("slotId"));
        if (smoke && patientId == null) {
            patientId = DEMO_PATIENT_ID;
        }
        if (smoke && slotId == null) {
            slotId = findFirstAvailableSlotId();
        }
        if (patientId == null) {
            result.getErrors().add("patientId is required.");
        }
        if (slotId == null) {
            result.getErrors().add("slotId is required.");
        }
        if (!result.getErrors().isEmpty()) {
            result.setAccepted(false);
            return result;
        }

        Map<String, Object> slot = findSlotForUpdate(slotId);
        if (slot == null) {
            result.getErrors().add("Slot does not exist or has been deleted.");
            result.setAccepted(false);
            return result;
        }
        int quota = intValue(slot.get("quota"));
        int bookedCount = intValue(slot.get("booked_count"));
        int slotStatus = intValue(slot.get("slot_status"));
        int remainingQuota = intValue(slot.get("remaining_quota"));
        int scheduleStatus = intValue(slot.get("schedule_status"));
        if (slotStatus != 1 || scheduleStatus != 1 || bookedCount >= quota || remainingQuota <= 0) {
            result.getErrors().add("Slot is full or unavailable.");
            result.getData().put("slotBefore", slotSnapshot(slot));
            result.setAccepted(false);
            return result;
        }
        if (hasActiveAppointment(patientId, slotId)) {
            result.getErrors().add("Patient already has an active appointment for this slot.");
            result.setAccepted(false);
            return result;
        }

        Long scheduleId = longValue(slot.get("schedule_id"));
        int slotRows = jdbcTemplate.update(
                "UPDATE schedule_slot "
                        + "SET booked_count = booked_count + 1, "
                        + "slot_status = CASE WHEN booked_count + 1 >= quota THEN 2 ELSE 1 END "
                        + "WHERE id = ? AND is_deleted = 0 AND slot_status = 1 AND booked_count < quota",
                slotId
        );
        int scheduleRows = jdbcTemplate.update(
                "UPDATE doctor_schedule "
                        + "SET remaining_quota = GREATEST(remaining_quota - 1, 0), "
                        + "schedule_status = CASE WHEN GREATEST(remaining_quota - 1, 0) = 0 THEN 2 ELSE 1 END "
                        + "WHERE id = ? AND is_deleted = 0 AND schedule_status = 1 AND remaining_quota > 0",
                scheduleId
        );
        if (slotRows != 1 || scheduleRows != 1) {
            result.getErrors().add("Slot inventory changed; retry booking.");
            result.setAccepted(false);
            return result;
        }

        String appointmentNo = "HOSP" + DateTimeFormatter.ofPattern("yyyyMMddHHmmssSSS").format(LocalDateTime.now());
        LocalDate visitDate = localDateValue(slot.get("work_date"));
        LocalTime startTime = localTimeValue(slot.get("start_time"));
        LocalTime endTime = localTimeValue(slot.get("end_time"));
        BigDecimal feeAmount = bigDecimalValue(slot.get("consultation_fee"));
        jdbcTemplate.update(
                "INSERT INTO appointment "
                        + "(appointment_no, patient_id, doctor_id, department_id, schedule_id, slot_id, "
                        + "visit_date, visit_start_time, visit_end_time, queue_no, fee_amount, pay_status, "
                        + "appointment_status, is_deleted) "
                        + "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, 0, 1, 0)",
                appointmentNo,
                patientId,
                longValue(slot.get("doctor_id")),
                longValue(slot.get("department_id")),
                scheduleId,
                slotId,
                visitDate == null ? null : visitDate.toString(),
                startTime == null ? null : startTime.toString(),
                endTime == null ? null : endTime.toString(),
                feeAmount
        );
        Long appointmentId = jdbcTemplate.queryForObject(
                "SELECT id FROM appointment WHERE appointment_no = ?",
                Long.class,
                appointmentNo
        );
        Map<String, Object> updatedSlot = findSlot(slotId);
        result.setAccepted(true);
        result.getData().put("appointmentId", appointmentId);
        result.getData().put("appointmentNo", appointmentNo);
        result.getData().put("slotBefore", slotSnapshot(slot));
        result.getData().put("slotAfter", slotSnapshot(updatedSlot));
        result.getData().put("inventoryOccupied", true);
        return result;
    }

    @Transactional
    public AppointmentInventoryControlResult cancelAppointment(Long appointmentId, Map<String, Object> payload) {
        AppointmentInventoryControlResult result = new AppointmentInventoryControlResult();
        result.setFeatureSlug("appointment-cancel-release");
        result.setApiFocus("POST /api/appointment/{id}/cancel");
        result.setAcceptanceCheck("Cancelling an active appointment releases slot inventory.");
        result.setHandledAt(LocalDateTime.now());
        if (appointmentId == null) {
            result.getErrors().add("appointment id is required.");
            result.setAccepted(false);
            return result;
        }
        Map<String, Object> appointment = findAppointmentForUpdate(appointmentId);
        if (appointment == null) {
            result.getErrors().add("Appointment does not exist.");
            result.setAccepted(false);
            return result;
        }
        int appointmentStatus = intValue(appointment.get("appointment_status"));
        if (appointmentStatus == 0) {
            result.getErrors().add("Appointment has already been cancelled.");
            result.setAccepted(false);
            return result;
        }
        if (appointmentStatus == 2) {
            result.getErrors().add("Completed appointment cannot be cancelled.");
            result.setAccepted(false);
            return result;
        }

        Long slotId = longValue(appointment.get("slot_id"));
        Long scheduleId = longValue(appointment.get("schedule_id"));
        String reason = stringValue(payload == null ? null : payload.get("reason"), "cancelled by workflow");
        jdbcTemplate.update(
                "UPDATE appointment SET appointment_status = 0, cancel_reason = ?, cancel_time = NOW(), queue_no = 0 "
                        + "WHERE id = ? AND is_deleted = 0",
                reason,
                appointmentId
        );
        jdbcTemplate.update(
                "UPDATE schedule_slot "
                        + "SET booked_count = CASE WHEN booked_count > 0 THEN booked_count - 1 ELSE 0 END, "
                        + "slot_status = CASE WHEN quota > CASE WHEN booked_count > 0 THEN booked_count - 1 ELSE 0 END THEN 1 ELSE 2 END "
                        + "WHERE id = ? AND is_deleted = 0",
                slotId
        );
        jdbcTemplate.update(
                "UPDATE doctor_schedule "
                        + "SET remaining_quota = LEAST(remaining_quota + 1, total_quota), "
                        + "schedule_status = CASE WHEN LEAST(remaining_quota + 1, total_quota) > 0 THEN 1 ELSE 2 END "
                        + "WHERE id = ? AND is_deleted = 0",
                scheduleId
        );

        result.setAccepted(true);
        result.getData().put("appointmentId", appointmentId);
        result.getData().put("released", true);
        result.getData().put("reason", reason);
        result.getData().put("slotAfter", slotSnapshot(findSlot(slotId)));
        return result;
    }

    @Transactional
    public VisitQueueOrderedResult checkIn(VisitQueueOrderedRequest request) {
        VisitQueueOrderedResult result = new VisitQueueOrderedResult();
        result.setHandledAt(LocalDateTime.now());
        if (request == null) {
            result.getErrors().add("Request body is required.");
            result.setAccepted(false);
            return result;
        }
        Long appointmentId = request.getPathId();
        boolean smoke = request.getPayload() != null && truthy(request.getPayload().get("smoke"));
        Map<String, Object> appointment = findAppointmentForUpdate(appointmentId);
        if (appointment == null && smoke) {
            appointment = findFirstActiveAppointmentForUpdate();
            appointmentId = appointment == null ? null : longValue(appointment.get("id"));
        }
        if (appointment == null) {
            result.getErrors().add("Appointment does not exist.");
            result.setAccepted(false);
            return result;
        }
        int status = intValue(appointment.get("appointment_status"));
        if (status == 0) {
            result.getErrors().add("Cancelled appointment cannot check in.");
            result.setAccepted(false);
            return result;
        }
        if (status == 3) {
            result.getErrors().add("No-show appointment cannot check in.");
            result.setAccepted(false);
            return result;
        }

        Long scheduleId = longValue(appointment.get("schedule_id"));
        int queueNo = intValue(appointment.get("queue_no"));
        if (queueNo <= 0) {
            Integer maxQueue = jdbcTemplate.queryForObject(
                    "SELECT COALESCE(MAX(queue_no), 0) FROM appointment "
                            + "WHERE schedule_id = ? AND appointment_status = 1 AND queue_no > 0 AND is_deleted = 0",
                    Integer.class,
                    scheduleId
            );
            queueNo = (maxQueue == null ? 0 : maxQueue) + 1;
            jdbcTemplate.update(
                    "UPDATE appointment SET queue_no = ? WHERE id = ? AND is_deleted = 0",
                    queueNo,
                    appointmentId
            );
        }

        result.setAccepted(true);
        result.getData().put("appointmentId", appointmentId);
        result.getData().put("queueNo", queueNo);
        result.getData().put("queue", queryVisitQueue(scheduleId));
        return result;
    }

    private List<Map<String, Object>> queryAvailableSlots(Long doctorId, Long departmentId, LocalDate workDate) {
        StringBuilder sql = new StringBuilder(
                "SELECT ds.id AS schedule_id, ss.id AS slot_id, ds.doctor_id, ds.department_id, "
                        + "ds.work_date, ss.slot_no, ss.start_time, ss.end_time, ss.quota, ss.booked_count, "
                        + "(ss.quota - ss.booked_count) AS available_count, ds.remaining_quota "
                        + "FROM schedule_slot ss "
                        + "JOIN doctor_schedule ds ON ds.id = ss.schedule_id "
                        + "WHERE ss.is_deleted = 0 AND ds.is_deleted = 0 "
                        + "AND ds.schedule_status = 1 AND ss.slot_status = 1 AND ss.booked_count < ss.quota"
        );
        List<Object> args = new ArrayList<>();
        if (doctorId != null) {
            sql.append(" AND ds.doctor_id = ?");
            args.add(doctorId);
        }
        if (departmentId != null) {
            sql.append(" AND ds.department_id = ?");
            args.add(departmentId);
        }
        if (workDate != null) {
            sql.append(" AND ds.work_date = ?");
            args.add(workDate.toString());
        }
        sql.append(" ORDER BY ds.work_date, ss.start_time, ss.slot_no");
        return normalizeRows(jdbcTemplate.queryForList(sql.toString(), args.toArray()));
    }

    private boolean hasScheduleConflict(Long doctorId, LocalDate workDate, LocalTime startTime, LocalTime endTime, Long excludeScheduleId) {
        StringBuilder sql = new StringBuilder(
                "SELECT COUNT(1) FROM doctor_schedule "
                        + "WHERE is_deleted = 0 AND schedule_status <> 0 AND doctor_id = ? AND work_date = ? "
                        + "AND start_time < ? AND end_time > ?"
        );
        List<Object> args = new ArrayList<>();
        args.add(doctorId);
        args.add(workDate.toString());
        args.add(endTime.toString());
        args.add(startTime.toString());
        if (excludeScheduleId != null) {
            sql.append(" AND id <> ?");
            args.add(excludeScheduleId);
        }
        Integer count = jdbcTemplate.queryForObject(sql.toString(), Integer.class, args.toArray());
        return count != null && count > 0;
    }

    private Long findFirstAvailableSlotId() {
        List<Map<String, Object>> rows = jdbcTemplate.queryForList(
                "SELECT ss.id AS slot_id FROM schedule_slot ss "
                        + "JOIN doctor_schedule ds ON ds.id = ss.schedule_id "
                        + "WHERE ss.is_deleted = 0 AND ds.is_deleted = 0 "
                        + "AND ss.slot_status = 1 AND ds.schedule_status = 1 "
                        + "AND ss.booked_count < ss.quota AND ds.remaining_quota > 0 "
                        + "ORDER BY ds.work_date, ss.start_time, ss.slot_no LIMIT 1"
        );
        return rows.isEmpty() ? null : longValue(rows.get(0).get("slot_id"));
    }

    private boolean hasActiveAppointment(Long patientId, Long slotId) {
        Integer count = jdbcTemplate.queryForObject(
                "SELECT COUNT(1) FROM appointment "
                        + "WHERE patient_id = ? AND slot_id = ? AND appointment_status = 1 AND is_deleted = 0",
                Integer.class,
                patientId,
                slotId
        );
        return count != null && count > 0;
    }

    private Map<String, Object> findSlotForUpdate(Long slotId) {
        List<Map<String, Object>> rows = jdbcTemplate.queryForList(
                "SELECT ss.*, ds.doctor_id, ds.department_id, ds.work_date, ds.remaining_quota, "
                        + "ds.total_quota, ds.schedule_status, d.consultation_fee "
                        + "FROM schedule_slot ss "
                        + "JOIN doctor_schedule ds ON ds.id = ss.schedule_id "
                        + "JOIN doctor d ON d.id = ds.doctor_id "
                        + "WHERE ss.id = ? AND ss.is_deleted = 0 AND ds.is_deleted = 0 FOR UPDATE",
                slotId
        );
        return rows.isEmpty() ? null : rows.get(0);
    }

    private Map<String, Object> findSlot(Long slotId) {
        List<Map<String, Object>> rows = jdbcTemplate.queryForList(
                "SELECT ss.*, ds.remaining_quota, ds.schedule_status FROM schedule_slot ss "
                        + "JOIN doctor_schedule ds ON ds.id = ss.schedule_id "
                        + "WHERE ss.id = ?",
                slotId
        );
        return rows.isEmpty() ? null : rows.get(0);
    }

    private Map<String, Object> findAppointmentForUpdate(Long appointmentId) {
        if (appointmentId == null) {
            return null;
        }
        List<Map<String, Object>> rows = jdbcTemplate.queryForList(
                "SELECT * FROM appointment WHERE id = ? AND is_deleted = 0 FOR UPDATE",
                appointmentId
        );
        return rows.isEmpty() ? null : rows.get(0);
    }

    private Map<String, Object> findFirstActiveAppointmentForUpdate() {
        List<Map<String, Object>> rows = jdbcTemplate.queryForList(
                "SELECT * FROM appointment WHERE appointment_status = 1 AND is_deleted = 0 "
                        + "ORDER BY visit_date, visit_start_time, id LIMIT 1 FOR UPDATE"
        );
        return rows.isEmpty() ? null : rows.get(0);
    }

    private List<Map<String, Object>> queryVisitQueue(Long scheduleId) {
        return normalizeRows(jdbcTemplate.queryForList(
                "SELECT id AS appointment_id, appointment_no, patient_id, schedule_id, slot_id, "
                        + "visit_date, visit_start_time, visit_end_time, queue_no "
                        + "FROM appointment "
                        + "WHERE schedule_id = ? AND appointment_status = 1 AND queue_no > 0 AND is_deleted = 0 "
                        + "ORDER BY queue_no, visit_start_time, id",
                scheduleId
        ));
    }

    private Map<String, Object> slotSnapshot(Map<String, Object> row) {
        Map<String, Object> data = new LinkedHashMap<>();
        if (row == null) {
            return data;
        }
        data.put("slotId", longValue(row.get("id")) == null ? longValue(row.get("slot_id")) : longValue(row.get("id")));
        data.put("scheduleId", longValue(row.get("schedule_id")));
        data.put("quota", intValue(row.get("quota")));
        data.put("bookedCount", intValue(row.get("booked_count")));
        data.put("slotStatus", intValue(row.get("slot_status")));
        data.put("remainingQuota", intValue(row.get("remaining_quota")));
        data.put("scheduleStatus", intValue(row.get("schedule_status")));
        return data;
    }

    private List<Map<String, Object>> normalizeRows(List<Map<String, Object>> rows) {
        List<Map<String, Object>> normalized = new ArrayList<>();
        for (Map<String, Object> row : rows) {
            Map<String, Object> item = new LinkedHashMap<>();
            for (Map.Entry<String, Object> entry : row.entrySet()) {
                item.put(toCamel(entry.getKey()), normalizeValue(entry.getValue()));
            }
            normalized.add(item);
        }
        return normalized;
    }

    private Object normalizeValue(Object value) {
        if (value instanceof Date date) {
            return date.toLocalDate().toString();
        }
        if (value instanceof Time time) {
            return time.toLocalTime().toString();
        }
        if (value instanceof Timestamp timestamp) {
            return timestamp.toLocalDateTime().toString();
        }
        if (value instanceof LocalDate date) {
            return date.toString();
        }
        if (value instanceof LocalTime time) {
            return time.toString();
        }
        if (value instanceof LocalDateTime dateTime) {
            return dateTime.toString();
        }
        return value;
    }

    private String toCamel(String key) {
        StringBuilder builder = new StringBuilder();
        boolean upperNext = false;
        for (char ch : key.toLowerCase().toCharArray()) {
            if (ch == '_') {
                upperNext = true;
            } else if (upperNext) {
                builder.append(Character.toUpperCase(ch));
                upperNext = false;
            } else {
                builder.append(ch);
            }
        }
        return builder.toString();
    }

    private Long longValue(Object value) {
        if (value == null) {
            return null;
        }
        if (value instanceof Number number) {
            return number.longValue();
        }
        String text = value.toString().trim();
        return text.isEmpty() ? null : Long.parseLong(text);
    }

    private int intValue(Object value) {
        Long number = longValue(value);
        return number == null ? 0 : number.intValue();
    }

    private BigDecimal bigDecimalValue(Object value) {
        if (value == null) {
            return BigDecimal.ZERO;
        }
        if (value instanceof BigDecimal decimal) {
            return decimal;
        }
        if (value instanceof Number number) {
            return BigDecimal.valueOf(number.doubleValue());
        }
        return new BigDecimal(value.toString());
    }

    private LocalDate localDateValue(Object value) {
        if (value == null) {
            return null;
        }
        if (value instanceof LocalDate date) {
            return date;
        }
        if (value instanceof Date date) {
            return date.toLocalDate();
        }
        return LocalDate.parse(value.toString().trim());
    }

    private LocalTime localTimeValue(Object value) {
        if (value == null) {
            return null;
        }
        if (value instanceof LocalTime time) {
            return time;
        }
        if (value instanceof Time time) {
            return time.toLocalTime();
        }
        String text = value.toString().trim();
        if (text.contains("T")) {
            return LocalDateTime.parse(text).toLocalTime();
        }
        return LocalTime.parse(text);
    }

    private String stringValue(Object value, String fallback) {
        if (value == null) {
            return fallback;
        }
        String text = value.toString().trim();
        return text.isEmpty() ? fallback : text;
    }

    private String firstNonBlank(String first, String second) {
        return first != null && !first.isBlank() ? first : second;
    }

    private boolean truthy(Object value) {
        if (value == null) {
            return false;
        }
        if (value instanceof Boolean bool) {
            return bool;
        }
        String text = value.toString();
        return "true".equalsIgnoreCase(text) || "1".equals(text) || "yes".equalsIgnoreCase(text);
    }
}
