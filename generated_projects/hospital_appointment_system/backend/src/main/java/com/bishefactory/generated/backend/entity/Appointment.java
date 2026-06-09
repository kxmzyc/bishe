package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;

/**
 * 预约挂号表，记录患者对医生排班号源的预约信息
 */
@TableName("appointment")
public class Appointment {

    /**
     * 预约挂号主键ID
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 预约单号，全系统唯一，用于查询和支付对账
     */
    @TableField("appointment_no")
    private String appointmentNo;

    /**
     * 患者ID
     */
    @TableField("patient_id")
    private Long patientId;

    /**
     * 医生ID
     */
    @TableField("doctor_id")
    private Long doctorId;

    /**
     * 科室ID
     */
    @TableField("department_id")
    private Long departmentId;

    /**
     * 医生排班ID
     */
    @TableField("schedule_id")
    private Long scheduleId;

    /**
     * 号源时段ID
     */
    @TableField("slot_id")
    private Long slotId;

    /**
     * 就诊日期，冗余自排班日期，便于快速查询
     */
    @TableField("visit_date")
    private LocalDate visitDate;

    /**
     * 预计就诊开始时间，冗余自号源开始时间
     */
    @TableField("visit_start_time")
    private LocalDateTime visitStartTime;

    /**
     * 预计就诊结束时间，冗余自号源结束时间
     */
    @TableField("visit_end_time")
    private LocalDateTime visitEndTime;

    /**
     * 就诊排队号，通常取号源序号
     */
    @TableField("queue_no")
    private Integer queueNo;

    /**
     * 挂号费用金额，单位元
     */
    @TableField("fee_amount")
    private BigDecimal feeAmount;

    /**
     * 支付状态：0未支付，1已支付，2已退款
     */
    @TableField("pay_status")
    private Integer payStatus;

    /**
     * 预约状态：0已取消，1待就诊，2已完成，3爽约
     */
    @TableField("appointment_status")
    private Integer appointmentStatus;

    /**
     * 取消原因，预约取消时填写
     */
    @TableField("cancel_reason")
    private String cancelReason;

    /**
     * 取消时间
     */
    @TableField("cancel_time")
    private LocalDateTime cancelTime;

    /**
     * 记录创建时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 记录最后更新时间
     */
    @TableField("update_time")
    private LocalDateTime updateTime;

    /**
     * 逻辑删除标识：0未删除，1已删除
     */
    @TableField("is_deleted")
    @TableLogic
    private Integer isDeleted;

    public Long getId() {
        return id;
    }

    public void setId(Long id) {
        this.id = id;
    }

    public String getAppointmentNo() {
        return appointmentNo;
    }

    public void setAppointmentNo(String appointmentNo) {
        this.appointmentNo = appointmentNo;
    }

    public Long getPatientId() {
        return patientId;
    }

    public void setPatientId(Long patientId) {
        this.patientId = patientId;
    }

    public Long getDoctorId() {
        return doctorId;
    }

    public void setDoctorId(Long doctorId) {
        this.doctorId = doctorId;
    }

    public Long getDepartmentId() {
        return departmentId;
    }

    public void setDepartmentId(Long departmentId) {
        this.departmentId = departmentId;
    }

    public Long getScheduleId() {
        return scheduleId;
    }

    public void setScheduleId(Long scheduleId) {
        this.scheduleId = scheduleId;
    }

    public Long getSlotId() {
        return slotId;
    }

    public void setSlotId(Long slotId) {
        this.slotId = slotId;
    }

    public LocalDate getVisitDate() {
        return visitDate;
    }

    public void setVisitDate(LocalDate visitDate) {
        this.visitDate = visitDate;
    }

    public LocalDateTime getVisitStartTime() {
        return visitStartTime;
    }

    public void setVisitStartTime(LocalDateTime visitStartTime) {
        this.visitStartTime = visitStartTime;
    }

    public LocalDateTime getVisitEndTime() {
        return visitEndTime;
    }

    public void setVisitEndTime(LocalDateTime visitEndTime) {
        this.visitEndTime = visitEndTime;
    }

    public Integer getQueueNo() {
        return queueNo;
    }

    public void setQueueNo(Integer queueNo) {
        this.queueNo = queueNo;
    }

    public BigDecimal getFeeAmount() {
        return feeAmount;
    }

    public void setFeeAmount(BigDecimal feeAmount) {
        this.feeAmount = feeAmount;
    }

    public Integer getPayStatus() {
        return payStatus;
    }

    public void setPayStatus(Integer payStatus) {
        this.payStatus = payStatus;
    }

    public Integer getAppointmentStatus() {
        return appointmentStatus;
    }

    public void setAppointmentStatus(Integer appointmentStatus) {
        this.appointmentStatus = appointmentStatus;
    }

    public String getCancelReason() {
        return cancelReason;
    }

    public void setCancelReason(String cancelReason) {
        this.cancelReason = cancelReason;
    }

    public LocalDateTime getCancelTime() {
        return cancelTime;
    }

    public void setCancelTime(LocalDateTime cancelTime) {
        this.cancelTime = cancelTime;
    }

    public LocalDateTime getCreateTime() {
        return createTime;
    }

    public void setCreateTime(LocalDateTime createTime) {
        this.createTime = createTime;
    }

    public LocalDateTime getUpdateTime() {
        return updateTime;
    }

    public void setUpdateTime(LocalDateTime updateTime) {
        this.updateTime = updateTime;
    }

    public Integer getIsDeleted() {
        return isDeleted;
    }

    public void setIsDeleted(Integer isDeleted) {
        this.isDeleted = isDeleted;
    }

}
