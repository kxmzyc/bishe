package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 交易订单表，记录买家向卖家购买二手书形成的订单主信息
 */
@TableName("trade_order")
public class TradeOrder {

    /**
     * 订单主键ID，系统自动生成，唯一标识一笔交易订单
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 订单编号，业务唯一，用于支付、查询和售后关联
     */
    @TableField("order_no")
    private String orderNo;

    /**
     * 买家用户ID，关联sys_user.id
     */
    @TableField("buyer_id")
    private Long buyerId;

    /**
     * 卖家用户ID，关联sys_user.id；一个订单只对应一个卖家
     */
    @TableField("seller_id")
    private Long sellerId;

    /**
     * 收货地址ID，关联user_address.id；线下自提订单可为空
     */
    @TableField("address_id")
    private Long addressId;

    /**
     * 订单商品总金额，单位元，不含运费优惠时等于各明细小计之和
     */
    @TableField("total_amount")
    private BigDecimal totalAmount;

    /**
     * 运费金额，单位元，线下交易或包邮时为0
     */
    @TableField("freight_amount")
    private BigDecimal freightAmount;

    /**
     * 应付金额，单位元，通常为商品总额加运费
     */
    @TableField("pay_amount")
    private BigDecimal payAmount;

    /**
     * 交易方式：1线上邮寄，2线下自提
     */
    @TableField("trade_type")
    private Integer tradeType;

    /**
     * 支付状态：0未支付，1已支付，2已退款
     */
    @TableField("pay_status")
    private Integer payStatus;

    /**
     * 订单状态：0待付款，1待发货，2待收货，3已完成，4已取消，5退款中，6已退款
     */
    @TableField("order_status")
    private Integer orderStatus;

    /**
     * 买家下单备注，例如希望发货时间或线下交易地点
     */
    @TableField("buyer_remark")
    private String buyerRemark;

    /**
     * 订单取消原因，由买家、卖家或系统取消时记录
     */
    @TableField("cancel_reason")
    private String cancelReason;

    /**
     * 支付完成时间
     */
    @TableField("pay_time")
    private LocalDateTime payTime;

    /**
     * 卖家发货时间
     */
    @TableField("ship_time")
    private LocalDateTime shipTime;

    /**
     * 订单完成时间，买家确认收货或系统自动完成时记录
     */
    @TableField("finish_time")
    private LocalDateTime finishTime;

    /**
     * 创建时间，记录订单生成时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录订单状态最近一次变化时间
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

    public String getOrderNo() {
        return orderNo;
    }

    public void setOrderNo(String orderNo) {
        this.orderNo = orderNo;
    }

    public Long getBuyerId() {
        return buyerId;
    }

    public void setBuyerId(Long buyerId) {
        this.buyerId = buyerId;
    }

    public Long getSellerId() {
        return sellerId;
    }

    public void setSellerId(Long sellerId) {
        this.sellerId = sellerId;
    }

    public Long getAddressId() {
        return addressId;
    }

    public void setAddressId(Long addressId) {
        this.addressId = addressId;
    }

    public BigDecimal getTotalAmount() {
        return totalAmount;
    }

    public void setTotalAmount(BigDecimal totalAmount) {
        this.totalAmount = totalAmount;
    }

    public BigDecimal getFreightAmount() {
        return freightAmount;
    }

    public void setFreightAmount(BigDecimal freightAmount) {
        this.freightAmount = freightAmount;
    }

    public BigDecimal getPayAmount() {
        return payAmount;
    }

    public void setPayAmount(BigDecimal payAmount) {
        this.payAmount = payAmount;
    }

    public Integer getTradeType() {
        return tradeType;
    }

    public void setTradeType(Integer tradeType) {
        this.tradeType = tradeType;
    }

    public Integer getPayStatus() {
        return payStatus;
    }

    public void setPayStatus(Integer payStatus) {
        this.payStatus = payStatus;
    }

    public Integer getOrderStatus() {
        return orderStatus;
    }

    public void setOrderStatus(Integer orderStatus) {
        this.orderStatus = orderStatus;
    }

    public String getBuyerRemark() {
        return buyerRemark;
    }

    public void setBuyerRemark(String buyerRemark) {
        this.buyerRemark = buyerRemark;
    }

    public String getCancelReason() {
        return cancelReason;
    }

    public void setCancelReason(String cancelReason) {
        this.cancelReason = cancelReason;
    }

    public LocalDateTime getPayTime() {
        return payTime;
    }

    public void setPayTime(LocalDateTime payTime) {
        this.payTime = payTime;
    }

    public LocalDateTime getShipTime() {
        return shipTime;
    }

    public void setShipTime(LocalDateTime shipTime) {
        this.shipTime = shipTime;
    }

    public LocalDateTime getFinishTime() {
        return finishTime;
    }

    public void setFinishTime(LocalDateTime finishTime) {
        this.finishTime = finishTime;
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
