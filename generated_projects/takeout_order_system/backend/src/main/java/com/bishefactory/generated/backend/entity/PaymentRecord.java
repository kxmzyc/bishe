package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 支付记录表，存储订单支付流水、支付渠道、支付状态和退款信息
 */
@TableName("payment_record")
public class PaymentRecord {

    /**
     * 支付记录主键ID，支付流水的唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 订单ID，关联order_info.id，一个订单通常对应一条成功支付记录
     */
    @TableField("order_id")
    private Long orderId;

    /**
     * 系统支付流水号，业务唯一，用于对账和退款
     */
    @TableField("payment_no")
    private String paymentNo;

    /**
     * 第三方支付平台交易号，例如支付宝或微信支付返回的流水号
     */
    @TableField("channel_trade_no")
    private String channelTradeNo;

    /**
     * 支付渠道：1微信支付，2支付宝，3余额支付，4现金支付
     */
    @TableField("pay_channel")
    private Integer payChannel;

    /**
     * 支付金额，单位元，应与订单实际支付金额保持一致
     */
    @TableField("pay_amount")
    private BigDecimal payAmount;

    /**
     * 支付记录状态：0待支付，1支付成功，2支付失败，3已退款
     */
    @TableField("payment_status")
    private Integer paymentStatus;

    /**
     * 支付成功时间，支付未完成时为空
     */
    @TableField("pay_time")
    private LocalDateTime payTime;

    /**
     * 已退款金额，发生退款时累加记录
     */
    @TableField("refund_amount")
    private BigDecimal refundAmount;

    /**
     * 最近一次退款时间，未退款时为空
     */
    @TableField("refund_time")
    private LocalDateTime refundTime;

    /**
     * 支付平台回调摘要内容，用于排查支付通知问题
     */
    @TableField("notify_content")
    private String notifyContent;

    /**
     * 创建时间，记录数据首次写入时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录数据最后一次修改时间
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

    public Long getOrderId() {
        return orderId;
    }

    public void setOrderId(Long orderId) {
        this.orderId = orderId;
    }

    public String getPaymentNo() {
        return paymentNo;
    }

    public void setPaymentNo(String paymentNo) {
        this.paymentNo = paymentNo;
    }

    public String getChannelTradeNo() {
        return channelTradeNo;
    }

    public void setChannelTradeNo(String channelTradeNo) {
        this.channelTradeNo = channelTradeNo;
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

    public Integer getPaymentStatus() {
        return paymentStatus;
    }

    public void setPaymentStatus(Integer paymentStatus) {
        this.paymentStatus = paymentStatus;
    }

    public LocalDateTime getPayTime() {
        return payTime;
    }

    public void setPayTime(LocalDateTime payTime) {
        this.payTime = payTime;
    }

    public BigDecimal getRefundAmount() {
        return refundAmount;
    }

    public void setRefundAmount(BigDecimal refundAmount) {
        this.refundAmount = refundAmount;
    }

    public LocalDateTime getRefundTime() {
        return refundTime;
    }

    public void setRefundTime(LocalDateTime refundTime) {
        this.refundTime = refundTime;
    }

    public String getNotifyContent() {
        return notifyContent;
    }

    public void setNotifyContent(String notifyContent) {
        this.notifyContent = notifyContent;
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
