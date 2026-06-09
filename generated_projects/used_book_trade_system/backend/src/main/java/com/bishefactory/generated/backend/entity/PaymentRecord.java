package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 支付记录表，记录订单支付、失败和退款等资金流水信息
 */
@TableName("payment_record")
public class PaymentRecord {

    /**
     * 支付记录主键ID，系统自动生成，唯一标识一次支付流水
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 所属订单ID，关联trade_order.id
     */
    @TableField("order_id")
    private Long orderId;

    /**
     * 订单编号快照，关联trade_order.order_no，便于与第三方支付流水对账
     */
    @TableField("order_no")
    private String orderNo;

    /**
     * 支付流水号，由支付平台或模拟支付模块生成
     */
    @TableField("pay_no")
    private String payNo;

    /**
     * 支付渠道：1余额支付，2支付宝，3微信支付，4线下支付
     */
    @TableField("pay_channel")
    private Integer payChannel;

    /**
     * 实际支付金额，单位元
     */
    @TableField("pay_amount")
    private BigDecimal payAmount;

    /**
     * 支付流水状态：0待支付，1支付成功，2支付失败，3已退款
     */
    @TableField("pay_status")
    private Integer payStatus;

    /**
     * 支付成功时间
     */
    @TableField("pay_time")
    private LocalDateTime payTime;

    /**
     * 退款完成时间
     */
    @TableField("refund_time")
    private LocalDateTime refundTime;

    /**
     * 支付备注，记录失败原因、退款说明或对账说明
     */
    @TableField("remark")
    private String remark;

    /**
     * 创建时间，记录支付流水创建时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录支付流水最近一次状态变化时间
     */
    @TableField("update_time")
    private LocalDateTime updateTime;

    /**
     * 逻辑删除标记：0未删除，1已删除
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

    public Long getOrderId() {
        return orderId;
    }

    public void setOrderId(Long orderId) {
        this.orderId = orderId;
    }

    public String getOrderNo() {
        return orderNo;
    }

    public void setOrderNo(String orderNo) {
        this.orderNo = orderNo;
    }

    public String getPayNo() {
        return payNo;
    }

    public void setPayNo(String payNo) {
        this.payNo = payNo;
    }

    public Integer getPayChannel() {
        return payChannel;
    }

    public void setPayChannel(Integer payChannel) {
        this.payChannel = payChannel;
    }

    public BigDecimal getPayAmount() {
        return payAmount;
    }

    public void setPayAmount(BigDecimal payAmount) {
        this.payAmount = payAmount;
    }

    public Integer getPayStatus() {
        return payStatus;
    }

    public void setPayStatus(Integer payStatus) {
        this.payStatus = payStatus;
    }

    public LocalDateTime getPayTime() {
        return payTime;
    }

    public void setPayTime(LocalDateTime payTime) {
        this.payTime = payTime;
    }

    public LocalDateTime getRefundTime() {
        return refundTime;
    }

    public void setRefundTime(LocalDateTime refundTime) {
        this.refundTime = refundTime;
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
