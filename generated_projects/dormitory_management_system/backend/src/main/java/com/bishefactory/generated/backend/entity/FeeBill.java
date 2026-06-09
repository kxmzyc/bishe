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
 * 费用账单表，记录学生住宿费、水电费等缴费信息
 */
@TableName("fee_bill")
public class FeeBill {

    /**
     * 主键ID，费用账单唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 账单编号，系统生成，业务唯一
     */
    @TableField("bill_no")
    private String billNo;

    /**
     * 缴费学生ID，关联student表主键
     */
    @TableField("student_id")
    private Long studentId;

    /**
     * 关联房间ID，关联dorm_room表主键，用于住宿费、水电费等账单归属
     */
    @TableField("room_id")
    private Long roomId;

    /**
     * 费用类型：1住宿费，2水费，3电费，4赔偿费，5其他
     */
    @TableField("fee_type")
    private Integer feeType;

    /**
     * 账单周期，例如2024-09或2024学年第一学期
     */
    @TableField("bill_period")
    private String billPeriod;

    /**
     * 应缴金额，单位元
     */
    @TableField("amount")
    private BigDecimal amount;

    /**
     * 已缴金额，单位元
     */
    @TableField("paid_amount")
    private BigDecimal paidAmount;

    /**
     * 缴费截止日期
     */
    @TableField("due_date")
    private LocalDate dueDate;

    /**
     * 缴费完成时间，未支付时为空
     */
    @TableField("pay_time")
    private LocalDateTime payTime;

    /**
     * 支付方式：1现金，2支付宝，3微信，4银行卡，5其他
     */
    @TableField("pay_method")
    private Integer payMethod;

    /**
     * 账单状态：1待缴费，2部分缴费，3已缴费，4已逾期，5已取消
     */
    @TableField("status")
    private Integer status;

    /**
     * 账单备注，例如费用说明或减免原因
     */
    @TableField("remark")
    private String remark;

    /**
     * 创建时间，记录账单生成时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录账单最后一次修改时间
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

    public String getBillNo() {
        return billNo;
    }

    public void setBillNo(String billNo) {
        this.billNo = billNo;
    }

    public Long getStudentId() {
        return studentId;
    }

    public void setStudentId(Long studentId) {
        this.studentId = studentId;
    }

    public Long getRoomId() {
        return roomId;
    }

    public void setRoomId(Long roomId) {
        this.roomId = roomId;
    }

    public Integer getFeeType() {
        return feeType;
    }

    public void setFeeType(Integer feeType) {
        this.feeType = feeType;
    }

    public String getBillPeriod() {
        return billPeriod;
    }

    public void setBillPeriod(String billPeriod) {
        this.billPeriod = billPeriod;
    }

    public BigDecimal getAmount() {
        return amount;
    }

    public void setAmount(BigDecimal amount) {
        this.amount = amount;
    }

    public BigDecimal getPaidAmount() {
        return paidAmount;
    }

    public void setPaidAmount(BigDecimal paidAmount) {
        this.paidAmount = paidAmount;
    }

    public LocalDate getDueDate() {
        return dueDate;
    }

    public void setDueDate(LocalDate dueDate) {
        this.dueDate = dueDate;
    }

    public LocalDateTime getPayTime() {
        return payTime;
    }

    public void setPayTime(LocalDateTime payTime) {
        this.payTime = payTime;
    }

    public Integer getPayMethod() {
        return payMethod;
    }

    public void setPayMethod(Integer payMethod) {
        this.payMethod = payMethod;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
    }

    public String getRemark() {
        return remark;
    }

    public void setRemark(String remark) {
        this.remark = remark;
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
