## 1. `AppointmentOrderServiceImpl.java`

```java
package com.hospital.appointment.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.hospital.appointment.dto.AppointmentCancelCommand;
import com.hospital.appointment.dto.AppointmentCreateCommand;
import com.hospital.appointment.entity.AppointmentOrder;
import com.hospital.appointment.entity.Doctor;
import com.hospital.appointment.entity.DoctorSchedule;
import com.hospital.appointment.entity.Patient;
import com.hospital.appointment.enums.AppointmentPeriod;
import com.hospital.appointment.enums.OrderStatus;
import com.hospital.appointment.enums.ScheduleStatus;
import com.hospital.appointment.exception.BusinessException;
import com.hospital.appointment.mapper.AppointmentOrderMapper;
import com.hospital.appointment.mapper.DoctorMapper;
import com.hospital.appointment.mapper.DoctorScheduleMapper;
import com.hospital.appointment.mapper.PatientMapper;
import com.hospital.appointment.service.AppointmentOrderService;
import lombok.RequiredArgsConstructor;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.EnumSet;
import java.util.Set;
import java.util.UUID;

/**
 * 预约挂号核心服务：
 * 1. 校验患者、医生排班、预约时间窗口
 * 2. 校验同一患者同一就诊时段不能重复预约
 * 3. 使用条件 UPDATE 实现号源库存并发扣减
 * 4. 创建待支付挂号订单
 * 5. 取消未支付订单并归还号源
 */
@Service
@RequiredArgsConstructor
@Transactional(rollbackFor = Exception.class)
public class AppointmentOrderServiceImpl
        extends ServiceImpl<AppointmentOrderMapper, AppointmentOrder>
        implements AppointmentOrderService {

    private final PatientMapper patientMapper;
    private final DoctorMapper doctorMapper;
    private final DoctorScheduleMapper doctorScheduleMapper;

    /**
     * 对业务来说仍然有效、会占用号源的订单状态。
     * CANCELLED / REFUNDED 不占用号源。
     */
    private static final Set<OrderStatus> OCCUPY_STOCK_STATUSES = EnumSet.of(
            OrderStatus.UNPAID,
            OrderStatus.PAID,
            OrderStatus.CHECKED_IN,
            OrderStatus.COMPLETED,
            OrderStatus.REFUNDING
    );

    /**
     * 创建预约挂号订单。
     *
     * 并发控制重点：
     * - 不使用“先查库存再更新库存”的非原子写法；
     * - 使用 UPDATE doctor_schedule
     *   SET available_num = available_num - 1
     *   WHERE id = ? AND available_num > 0 AND status = OPEN
     *   让数据库保证并发扣减的原子性；
     * - 患者重复预约除代码校验外，建议数据库增加唯一索引：
     *   uk_patient_schedule_active(patient_id, schedule_id, deleted)
     *   或结合业务状态做约束。
     */
    @Override
    public Long createAppointment(AppointmentCreateCommand command) {
        if (command == null) {
            throw new BusinessException("预约参数不能为空");
        }
        if (command.getPatientId() == null || command.getDoctorScheduleId() == null) {
            throw new BusinessException("患者ID和排班ID不能为空");
        }

        Patient patient = patientMapper.selectById(command.getPatientId());
        if (patient == null) {
            throw new BusinessException("患者不存在");
        }
        if (!Boolean.TRUE.equals(patient.getEnabled())) {
            throw new BusinessException("患者账号已被禁用，不能预约挂号");
        }

        DoctorSchedule schedule = doctorScheduleMapper.selectById(command.getDoctorScheduleId());
        if (schedule == null) {
            throw new BusinessException("医生排班不存在");
        }
        if (schedule.getStatus() != ScheduleStatus.OPEN) {
            throw new BusinessException("当前排班未开放预约");
        }
        if (schedule.getVisitDate().isBefore(LocalDate.now())) {
            throw new BusinessException("不能预约历史日期的号源");
        }
        if (schedule.getStopRegisterTime() != null
                && LocalDateTime.now().isAfter(schedule.getStopRegisterTime())) {
            throw new BusinessException("当前排班已停止挂号");
        }

        Doctor doctor = doctorMapper.selectById(schedule.getDoctorId());
        if (doctor == null || !Boolean.TRUE.equals(doctor.getEnabled())) {
            throw new BusinessException("医生不存在或已停诊");
        }

        checkAppointmentConflict(
                command.getPatientId(),
                schedule.getId(),
                schedule.getVisitDate(),
                schedule.getPeriod()
        );

        // 原子扣减库存：affectedRows = 1 表示扣减成功；0 表示无库存或排班状态已变化。
        int stockUpdated = doctorScheduleMapper.update(
                null,
                new LambdaUpdateWrapper<DoctorSchedule>()
                        .eq(DoctorSchedule::getId, schedule.getId())
                        .eq(DoctorSchedule::getStatus, ScheduleStatus.OPEN)
                        .gt(DoctorSchedule::getAvailableNum, 0)
                        .setSql("available_num = available_num - 1")
                        .setSql("version = version + 1")
        );

        if (stockUpdated != 1) {
            throw new BusinessException("号源已被抢完，请选择其他时间");
        }

        AppointmentOrder order = new AppointmentOrder();
        order.setOrderNo(generateOrderNo());
        order.setPatientId(patient.getId());
        order.setPatientName(patient.getRealName());
        order.setDoctorId(doctor.getId());
        order.setDoctorName(doctor.getRealName());
        order.setDepartmentId(schedule.getDepartmentId());
        order.setDoctorScheduleId(schedule.getId());
        order.setVisitDate(schedule.getVisitDate());
        order.setPeriod(schedule.getPeriod());
        order.setAmount(schedule.getRegisterFee() == null ? BigDecimal.ZERO : schedule.getRegisterFee());
        order.setStatus(OrderStatus.UNPAID);
        order.setExpireTime(LocalDateTime.now().plusMinutes(15));
        order.setCreateTime(LocalDateTime.now());
        order.setUpdateTime(LocalDateTime.now());

        try {
            baseMapper.insert(order);
        } catch (DuplicateKeyException duplicateKeyException) {
            // 数据库唯一索引兜底：一旦并发下插入重复订单，需要补偿归还库存。
            releaseScheduleStock(schedule.getId());
            throw new BusinessException("请勿重复预约同一排班", duplicateKeyException);
        } catch (RuntimeException exception) {
            // 任意插入失败都需要释放刚才扣减的号源，保证库存最终一致。
            releaseScheduleStock(schedule.getId());
            throw exception;
        }

        return order.getId();
    }

    /**
     * 患者主动取消未支付订单。
     *
     * 状态机约束：
     * - 只有 UNPAID 可以直接取消；
     * - PAID 订单必须走退款申请流程，不能在这里直接取消；
     * - CHECKED_IN / COMPLETED 不允许取消。
     */
    @Override
    public void cancelUnpaidAppointment(AppointmentCancelCommand command) {
        if (command == null || command.getOrderId() == null || command.getPatientId() == null) {
            throw new BusinessException("取消预约参数不完整");
        }

        AppointmentOrder order = baseMapper.selectById(command.getOrderId());
        if (order == null) {
            throw new BusinessException("预约订单不存在");
        }
        if (!order.getPatientId().equals(command.getPatientId())) {
            throw new BusinessException("无权取消他人的预约订单");
        }
        if (order.getStatus() != OrderStatus.UNPAID) {
            throw new BusinessException("当前订单状态不允许直接取消，请按退款流程处理");
        }

        int updated = baseMapper.update(
                null,
                new LambdaUpdateWrapper<AppointmentOrder>()
                        .eq(AppointmentOrder::getId, order.getId())
                        .eq(AppointmentOrder::getStatus, OrderStatus.UNPAID)
                        .set(AppointmentOrder::getStatus, OrderStatus.CANCELLED)
                        .set(AppointmentOrder::getCancelReason,
                                command.getCancelReason() == null ? "患者主动取消" : command.getCancelReason())
                        .set(AppointmentOrder::getCancelTime, LocalDateTime.now())
                        .set(AppointmentOrder::getUpdateTime, LocalDateTime.now())
        );

        if (updated != 1) {
            throw new BusinessException("订单状态已变化，请刷新后重试");
        }

        releaseScheduleStock(order.getDoctorScheduleId());
    }

    /**
     * 关闭超时未支付订单。
     * 通常由定时任务调用，也可以在支付前做懒关闭。
     */
    @Override
    public void closeExpiredUnpaidOrder(Long orderId) {
        if (orderId == null) {
            throw new BusinessException("订单ID不能为空");
        }

        AppointmentOrder order = baseMapper.selectById(orderId);
        if (order == null) {
            return;
        }
        if (order.getStatus() != OrderStatus.UNPAID) {
            return;
        }
        if (order.getExpireTime() == null || LocalDateTime.now().isBefore(order.getExpireTime())) {
            return;
        }

        int updated = baseMapper.update(
                null,
                new LambdaUpdateWrapper<AppointmentOrder>()
                        .eq(AppointmentOrder::getId, order.getId())
                        .eq(AppointmentOrder::getStatus, OrderStatus.UNPAID)
                        .le(AppointmentOrder::getExpireTime, LocalDateTime.now())
                        .set(AppointmentOrder::getStatus, OrderStatus.CANCELLED)
                        .set(AppointmentOrder::getCancelReason, "超过支付时限自动取消")
                        .set(AppointmentOrder::getCancelTime, LocalDateTime.now())
                        .set(AppointmentOrder::getUpdateTime, LocalDateTime.now())
        );

        if (updated == 1) {
            releaseScheduleStock(order.getDoctorScheduleId());
        }
    }

    /**
     * 预约冲突校验：
     * - 同一患者同一天同一时间段不能存在多个有效预约；
     * - 同一患者同一个排班不能重复预约；
     * - 已取消、已退款订单不算冲突。
     */
    private void checkAppointmentConflict(
            Long patientId,
            Long scheduleId,
            LocalDate visitDate,
            AppointmentPeriod period
    ) {
        Long sameScheduleCount = baseMapper.selectCount(
                new LambdaQueryWrapper<AppointmentOrder>()
                        .eq(AppointmentOrder::getPatientId, patientId)
                        .eq(AppointmentOrder::getDoctorScheduleId, scheduleId)
                        .in(AppointmentOrder::getStatus, OCCUPY_STOCK_STATUSES)
        );
        if (sameScheduleCount != null && sameScheduleCount > 0) {
            throw new BusinessException("不能重复预约同一医生排班");
        }

        Long samePeriodCount = baseMapper.selectCount(
                new LambdaQueryWrapper<AppointmentOrder>()
                        .eq(AppointmentOrder::getPatientId, patientId)
                        .eq(AppointmentOrder::getVisitDate, visitDate)
                        .eq(AppointmentOrder::getPeriod, period)
                        .in(AppointmentOrder::getStatus, OCCUPY_STOCK_STATUSES)
        );
        if (samePeriodCount != null && samePeriodCount > 0) {
            throw new BusinessException("同一患者同一就诊时段已存在预约");
        }
    }

    /**
     * 归还号源。
     * 增加 lt(available_num, total_num) 是为了防止重复释放导致库存超过总量。
     */
    private void releaseScheduleStock(Long scheduleId) {
        if (scheduleId == null) {
            return;
        }

        doctorScheduleMapper.update(
                null,
                new LambdaUpdateWrapper<DoctorSchedule>()
                        .eq(DoctorSchedule::getId, scheduleId)
                        .lt(DoctorSchedule::getAvailableNum, DoctorSchedule::getTotalNum)
                        .setSql("available_num = available_num + 1")
                        .setSql("version = version + 1")
        );
    }

    private String generateOrderNo() {
        return "REG"
                + LocalDateTime.now().format(java.time.format.DateTimeFormatter.ofPattern("yyyyMMddHHmmssSSS"))
                + UUID.randomUUID().toString().replace("-", "").substring(0, 8).toUpperCase();
    }
}
```

---

## 2. `RegistrationFlowServiceImpl.java`

```java
package com.hospital.appointment.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.hospital.appointment.dto.CheckInCommand;
import com.hospital.appointment.dto.CompleteVisitCommand;
import com.hospital.appointment.dto.PaymentCommand;
import com.hospital.appointment.dto.RefundApplyCommand;
import com.hospital.appointment.dto.RefundAuditCommand;
import com.hospital.appointment.entity.AppointmentOrder;
import com.hospital.appointment.entity.DoctorSchedule;
import com.hospital.appointment.entity.RefundApply;
import com.hospital.appointment.entity.VisitRecord;
import com.hospital.appointment.enums.AuditResult;
import com.hospital.appointment.enums.OrderStatus;
import com.hospital.appointment.enums.OperatorRole;
import com.hospital.appointment.enums.RefundStatus;
import com.hospital.appointment.exception.BusinessException;
import com.hospital.appointment.mapper.AppointmentOrderMapper;
import com.hospital.appointment.mapper.DoctorScheduleMapper;
import com.hospital.appointment.mapper.RefundApplyMapper;
import com.hospital.appointment.mapper.VisitRecordMapper;
import com.hospital.appointment.service.RegistrationFlowService;
import lombok.RequiredArgsConstructor;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;

/**
 * 挂号订单流转服务：
 * 1. 支付确认
 * 2. 付费订单退款申请
 * 3. 财务/挂号员退款审核
 * 4. 到院签到
 * 5. 医生完成接诊
 *
 * 核心状态机：
 *
 * UNPAID
 *   -> PAID
 *   -> REFUNDING -> REFUNDED
 *   -> CHECKED_IN -> COMPLETED
 *
 * UNPAID
 *   -> CANCELLED
 *
 * REFUNDING
 *   -> PAID，表示退款审核驳回
 */
@Service
@RequiredArgsConstructor
@Transactional(rollbackFor = Exception.class)
public class RegistrationFlowServiceImpl
        extends ServiceImpl<AppointmentOrderMapper, AppointmentOrder>
        implements RegistrationFlowService {

    private final DoctorScheduleMapper doctorScheduleMapper;
    private final RefundApplyMapper refundApplyMapper;
    private final VisitRecordMapper visitRecordMapper;

    /**
     * 支付成功确认。
     *
     * 并发与幂等：
     * - 支付平台可能重复回调，所以相同 transactionNo 需要幂等返回；
     * - 使用 status = UNPAID 作为状态机 CAS 条件，防止重复支付、取消后支付；
     * - 如果订单已过期，先关闭订单并释放号源，再拒绝支付入账。
     */
    @Override
    public void confirmPayment(PaymentCommand command) {
        if (command == null || command.getOrderNo() == null) {
            throw new BusinessException("支付参数不完整");
        }

        AppointmentOrder order = baseMapper.selectOne(
                new LambdaQueryWrapper<AppointmentOrder>()
                        .eq(AppointmentOrder::getOrderNo, command.getOrderNo())
                        .last("limit 1")
        );

        if (order == null) {
            throw new BusinessException("订单不存在");
        }

        // 支付回调幂等处理：订单已支付且流水号一致，直接返回成功。
        if (order.getStatus() == OrderStatus.PAID
                && command.getTransactionNo() != null
                && command.getTransactionNo().equals(order.getTransactionNo())) {
            return;
        }

        if (order.getStatus() != OrderStatus.UNPAID) {
            throw new BusinessException("当前订单状态不允许支付");
        }

        if (order.getExpireTime() != null && LocalDateTime.now().isAfter(order.getExpireTime())) {
            closeExpiredOrder(order);
            throw new BusinessException("订单已超过支付时限，请重新预约");
        }

        BigDecimal payAmount = command.getPayAmount();
        if (payAmount == null || payAmount.compareTo(order.getAmount()) != 0) {
            throw new BusinessException("支付金额与订单金额不一致");
        }

        int updated = baseMapper.update(
                null,
                new LambdaUpdateWrapper<AppointmentOrder>()
                        .eq(AppointmentOrder::getId, order.getId())
                        .eq(AppointmentOrder::getStatus, OrderStatus.UNPAID)
                        .set(AppointmentOrder::getStatus, OrderStatus.PAID)
                        .set(AppointmentOrder::getPaymentChannel, command.getPaymentChannel())
                        .set(AppointmentOrder::getTransactionNo, command.getTransactionNo())
                        .set(AppointmentOrder::getPayTime, LocalDateTime.now())
                        .set(AppointmentOrder::getUpdateTime, LocalDateTime.now())
        );

        if (updated != 1) {
            throw new BusinessException("订单状态已变化，支付确认失败");
        }
    }

    /**
     * 患者对已支付订单发起退款申请。
     *
     * 业务边界：
     * - 只有订单本人可以申请退款；
     * - 只有 PAID 状态允许申请退款；
     * - 就诊当天一般不允许线上退款，避免患者临近就诊恶意占号；
     * - 创建退款申请和订单进入 REFUNDING 必须在同一事务内完成。
     */
    @Override
    public Long applyRefund(RefundApplyCommand command) {
        if (command == null || command.getOrderId() == null || command.getPatientId() == null) {
            throw new BusinessException("退款申请参数不完整");
        }

        AppointmentOrder order = baseMapper.selectById(command.getOrderId());
        if (order == null) {
            throw new BusinessException("订单不存在");
        }
        if (!order.getPatientId().equals(command.getPatientId())) {
            throw new BusinessException("无权申请他人的订单退款");
        }
        if (order.getStatus() != OrderStatus.PAID) {
            throw new BusinessException("只有已支付且未签到的订单可以申请退款");
        }
        if (!order.getVisitDate().isAfter(LocalDate.now())) {
            throw new BusinessException("就诊当天或过期订单不能线上退款，请到窗口处理");
        }

        int orderUpdated = baseMapper.update(
                null,
                new LambdaUpdateWrapper<AppointmentOrder>()
                        .eq(AppointmentOrder::getId, order.getId())
                        .eq(AppointmentOrder::getStatus, OrderStatus.PAID)
                        .set(AppointmentOrder::getStatus, OrderStatus.REFUNDING)
                        .set(AppointmentOrder::getUpdateTime, LocalDateTime.now())
        );

        if (orderUpdated != 1) {
            throw new BusinessException("订单状态已变化，退款申请失败");
        }

        RefundApply refundApply = new RefundApply();
        refundApply.setOrderId(order.getId());
        refundApply.setOrderNo(order.getOrderNo());
        refundApply.setPatientId(order.getPatientId());
        refundApply.setRefundAmount(order.getAmount());
        refundApply.setReason(command.getReason());
        refundApply.setStatus(RefundStatus.PENDING);
        refundApply.setApplyTime(LocalDateTime.now());
        refundApply.setCreateTime(LocalDateTime.now());
        refundApply.setUpdateTime(LocalDateTime.now());

        try {
            refundApplyMapper.insert(refundApply);
        } catch (DuplicateKeyException duplicateKeyException) {
            throw new BusinessException("该订单已存在退款申请，请勿重复提交", duplicateKeyException);
        }

        return refundApply.getId();
    }

    /**
     * 审核退款申请。
     *
     * 权限边界：
     * - 只有挂号员或财务人员可以审核；
     * - 患者、医生不能审核退款。
     *
     * 审核通过：
     * - REFUNDING -> REFUNDED
     * - 释放号源库存
     *
     * 审核驳回：
     * - REFUNDING -> PAID
     * - 不释放号源，患者仍可正常就诊
     */
    @Override
    public void auditRefund(RefundAuditCommand command) {
        if (command == null || command.getRefundApplyId() == null) {
            throw new BusinessException("退款审核参数不完整");
        }
        if (command.getOperatorRole() != OperatorRole.REGISTRAR
                && command.getOperatorRole() != OperatorRole.FINANCE) {
            throw new BusinessException("当前操作人无退款审核权限");
        }

        RefundApply refundApply = refundApplyMapper.selectById(command.getRefundApplyId());
        if (refundApply == null) {
            throw new BusinessException("退款申请不存在");
        }
        if (refundApply.getStatus() != RefundStatus.PENDING) {
            throw new BusinessException("退款申请已处理，请勿重复审核");
        }

        AppointmentOrder order = baseMapper.selectById(refundApply.getOrderId());
        if (order == null) {
            throw new BusinessException("关联订单不存在");
        }
        if (order.getStatus() != OrderStatus.REFUNDING) {
            throw new BusinessException("订单状态异常，无法审核退款");
        }

        LocalDateTime now = LocalDateTime.now();

        if (command.getAuditResult() == AuditResult.APPROVED) {
            approveRefund(command, refundApply, order, now);
        } else if (command.getAuditResult() == AuditResult.REJECTED) {
            rejectRefund(command, refundApply, order, now);
        } else {
            throw new BusinessException("未知的退款审核结果");
        }
    }

    /**
     * 到院签到。
     *
     * 业务约束：
     * - 只有挂号员、自助机可以签到；
     * - 必须是已支付订单；
     * - 只能在就诊当天签到；
     * - 签到后生成就诊记录；
     * - 使用订单状态 CAS 防止重复签到。
     */
    @Override
    public Long checkIn(CheckInCommand command) {
        if (command == null || command.getOrderId() == null) {
            throw new BusinessException("签到参数不完整");
        }
        if (command.getOperatorRole() != OperatorRole.REGISTRAR
                && command.getOperatorRole() != OperatorRole.SELF_SERVICE_MACHINE) {
            throw new BusinessException("当前操作人无签到权限");
        }

        AppointmentOrder order = baseMapper.selectById(command.getOrderId());
        if (order == null) {
            throw new BusinessException("订单不存在");
        }
        if (order.getStatus() != OrderStatus.PAID) {
            throw new BusinessException("只有已支付订单可以签到");
        }
        if (!LocalDate.now().equals(order.getVisitDate())) {
            throw new BusinessException("只能在就诊当天签到");
        }

        int orderUpdated = baseMapper.update(
                null,
                new LambdaUpdateWrapper<AppointmentOrder>()
                        .eq(AppointmentOrder::getId, order.getId())
                        .eq(AppointmentOrder::getStatus, OrderStatus.PAID)
                        .set(AppointmentOrder::getStatus, OrderStatus.CHECKED_IN)
                        .set(AppointmentOrder::getCheckInTime, LocalDateTime.now())
                        .set(AppointmentOrder::getUpdateTime, LocalDateTime.now())
        );

        if (orderUpdated != 1) {
            throw new BusinessException("订单状态已变化，签到失败");
        }

        VisitRecord visitRecord = new VisitRecord();
        visitRecord.setOrderId(order.getId());
        visitRecord.setOrderNo(order.getOrderNo());
        visitRecord.setPatientId(order.getPatientId());
        visitRecord.setDoctorId(order.getDoctorId());
        visitRecord.setDepartmentId(order.getDepartmentId());
        visitRecord.setVisitDate(order.getVisitDate());
        visitRecord.setCheckInTime(LocalDateTime.now());
        visitRecord.setCreateTime(LocalDateTime.now());
        visitRecord.setUpdateTime(LocalDateTime.now());

        try {
            visitRecordMapper.insert(visitRecord);
        } catch (DuplicateKeyException duplicateKeyException) {
            throw new BusinessException("该订单已完成签到，请勿重复操作", duplicateKeyException);
        }

        return visitRecord.getId();
    }

    /**
     * 医生完成接诊。
     *
     * 权限与数据边界：
     * - 只有订单所属医生可以完成接诊；
     * - 订单必须已签到；
     * - 接诊完成后订单进入 COMPLETED，不能再退款。
     */
    @Override
    public void completeVisit(CompleteVisitCommand command) {
        if (command == null || command.getOrderId() == null || command.getDoctorId() == null) {
            throw new BusinessException("完成接诊参数不完整");
        }

        AppointmentOrder order = baseMapper.selectById(command.getOrderId());
        if (order == null) {
            throw new BusinessException("订单不存在");
        }
        if (!order.getDoctorId().equals(command.getDoctorId())) {
            throw new BusinessException("医生无权完成非本人订单");
        }
        if (order.getStatus() != OrderStatus.CHECKED_IN) {
            throw new BusinessException("只有已签到订单可以完成接诊");
        }

        int orderUpdated = baseMapper.update(
                null,
                new LambdaUpdateWrapper<AppointmentOrder>()
                        .eq(AppointmentOrder::getId, order.getId())
                        .eq(AppointmentOrder::getStatus, OrderStatus.CHECKED_IN)
                        .eq(AppointmentOrder::getDoctorId, command.getDoctorId())
                        .set(AppointmentOrder::getStatus, OrderStatus.COMPLETED)
                        .set(AppointmentOrder::getFinishTime, LocalDateTime.now())
                        .set(AppointmentOrder::getUpdateTime, LocalDateTime.now())
        );

        if (orderUpdated != 1) {
            throw new BusinessException("订单状态已变化，完成接诊失败");
        }

        visitRecordMapper.update(
                null,
                new LambdaUpdateWrapper<VisitRecord>()
                        .eq(VisitRecord::getOrderId, order.getId())
                        .set(VisitRecord::getDiagnosis, command.getDiagnosis())
                        .set(VisitRecord::getDoctorAdvice, command.getDoctorAdvice())
                        .set(VisitRecord::getFinishTime, LocalDateTime.now())
                        .set(VisitRecord::getUpdateTime, LocalDateTime.now())
        );
    }

    private void approveRefund(
            RefundAuditCommand command,
            RefundApply refundApply,
            AppointmentOrder order,
            LocalDateTime now
    ) {
        int refundUpdated = refundApplyMapper.update(
                null,
                new LambdaUpdateWrapper<RefundApply>()
                        .eq(RefundApply::getId, refundApply.getId())
                        .eq(RefundApply::getStatus, RefundStatus.PENDING)
                        .set(RefundApply::getStatus, RefundStatus.APPROVED)
                        .set(RefundApply::getAuditorId, command.getOperatorId())
                        .set(RefundApply::getAuditorName, command.getOperatorName())
                        .set(RefundApply::getAuditRemark, command.getAuditRemark())
                        .set(RefundApply::getAuditTime, now)
                        .set(RefundApply::getUpdateTime, now)
        );

        if (refundUpdated != 1) {
            throw new BusinessException("退款申请状态已变化，请刷新后重试");
        }

        int orderUpdated = baseMapper.update(
                null,
                new LambdaUpdateWrapper<AppointmentOrder>()
                        .eq(AppointmentOrder::getId, order.getId())
                        .eq(AppointmentOrder::getStatus, OrderStatus.REFUNDING)
                        .set(AppointmentOrder::getStatus, OrderStatus.REFUNDED)
                        .set(AppointmentOrder::getRefundTime, now)
                        .set(AppointmentOrder::getUpdateTime, now)
        );

        if (orderUpdated != 1) {
            throw new BusinessException("订单状态已变化，退款审核失败");
        }

        releaseScheduleStock(order.getDoctorScheduleId());
    }

    private void rejectRefund(
            RefundAuditCommand command,
            RefundApply refundApply,
            AppointmentOrder order,
            LocalDateTime now
    ) {
        int refundUpdated = refundApplyMapper.update(
                null,
                new LambdaUpdateWrapper<RefundApply>()
                        .eq(RefundApply::getId, refundApply.getId())
                        .eq(RefundApply::getStatus, RefundStatus.PENDING)
                        .set(RefundApply::getStatus, RefundStatus.REJECTED)
                        .set(RefundApply::getAuditorId, command.getOperatorId())
                        .set(RefundApply::getAuditorName, command.getOperatorName())
                        .set(RefundApply::getAuditRemark, command.getAuditRemark())
                        .set(RefundApply::getAuditTime, now)
                        .set(RefundApply::getUpdateTime, now)
        );

        if (refundUpdated != 1) {
            throw new BusinessException("退款申请状态已变化，请刷新后重试");
        }

        int orderUpdated = baseMapper.update(
                null,
                new LambdaUpdateWrapper<AppointmentOrder>()
                        .eq(AppointmentOrder::getId, order.getId())
                        .eq(AppointmentOrder::getStatus, OrderStatus.REFUNDING)
                        .set(AppointmentOrder::getStatus, OrderStatus.PAID)
                        .set(AppointmentOrder::getUpdateTime, now)
        );

        if (orderUpdated != 1) {
            throw new BusinessException("订单状态已变化，退款驳回失败");
        }
    }

    /**
     * 支付前发现订单过期时进行懒关闭。
     */
    private void closeExpiredOrder(AppointmentOrder order) {
        int updated = baseMapper.update(
                null,
                new LambdaUpdateWrapper<AppointmentOrder>()
                        .eq(AppointmentOrder::getId, order.getId())
                        .eq(AppointmentOrder::getStatus, OrderStatus.UNPAID)
                        .le(AppointmentOrder::getExpireTime, LocalDateTime.now())
                        .set(AppointmentOrder::getStatus, OrderStatus.CANCELLED)
                        .set(AppointmentOrder::getCancelReason, "支付时订单已过期，系统自动取消")
                        .set(AppointmentOrder::getCancelTime, LocalDateTime.now())
                        .set(AppointmentOrder::getUpdateTime, LocalDateTime.now())
        );

        if (updated == 1) {
            releaseScheduleStock(order.getDoctorScheduleId());
        }
    }

    /**
     * 释放排班号源。
     * 通过 available_num < total_num 防止重复退款、重复取消导致库存被加爆。
     */
    private void releaseScheduleStock(Long doctorScheduleId) {
        if (doctorScheduleId == null) {
            return;
        }

        doctorScheduleMapper.update(
                null,
                new LambdaUpdateWrapper<DoctorSchedule>()
                        .eq(DoctorSchedule::getId, doctorScheduleId)
                        .lt(DoctorSchedule::getAvailableNum, DoctorSchedule::getTotalNum)
                        .setSql("available_num = available_num + 1")
                        .setSql("version = version + 1")
        );
    }
}
```
