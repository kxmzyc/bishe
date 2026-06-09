package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 订单主表，存储订单状态、金额、收货信息和支付概要
 */
@TableName("order_info")
public class OrderInfo {

    /**
     * 订单主键ID，订单的唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 订单编号，业务唯一，用于支付、查询和客服沟通
     */
    @TableField("order_no")
    private String orderNo;

    /**
     * 下单顾客用户ID，关联sys_user.id
     */
    @TableField("user_id")
    private Long userId;

    /**
     * 订单所属店铺ID，关联shop.id
     */
    @TableField("shop_id")
    private Long shopId;

    /**
     * 用户地址ID，关联user_address.id，允许为空以保留历史订单
     */
    @TableField("address_id")
    private Long addressId;

    /**
     * 订单收货人姓名快照，避免用户修改地址后影响历史订单
     */
    @TableField("receiver_name")
    private String receiverName;

    /**
     * 订单收货人手机号快照，避免用户修改地址后影响历史订单
     */
    @TableField("receiver_phone")
    private String receiverPhone;

    /**
     * 订单完整收货地址快照，包含省市区和详细地址
     */
    @TableField("receiver_address")
    private String receiverAddress;

    /**
     * 订单状态：10待支付，20已支付待接单，30商家已接单，40配送中，50已完成，60已取消，70已退款
     */
    @TableField("order_status")
    private Integer orderStatus;

    /**
     * 支付状态：0未支付，1已支付，2已退款
     */
    @TableField("pay_status")
    private Integer payStatus;

    /**
     * 配送方式：1平台配送，2商家配送，3到店自取
     */
    @TableField("delivery_type")
    private Integer deliveryType;

    /**
     * 订单备注，例如口味要求、餐具数量、配送要求
     */
    @TableField("remark")
    private String remark;

    /**
     * 菜品金额合计，不包含配送费和优惠
     */
    @TableField("dish_amount")
    private BigDecimal dishAmount;

    /**
     * 打包费合计，来源于订单明细打包费乘以数量
     */
    @TableField("packing_amount")
    private BigDecimal packingAmount;

    /**
     * 配送费金额，下单时根据店铺配置或距离计算
     */
    @TableField("delivery_fee")
    private BigDecimal deliveryFee;

    /**
     * 优惠金额，例如满减、优惠券抵扣
     */
    @TableField("discount_amount")
    private BigDecimal discountAmount;

    /**
     * 应付总金额，通常为菜品金额加打包费加配送费减优惠
     */
    @TableField("total_amount")
    private BigDecimal totalAmount;

    /**
     * 实际支付金额，支付成功后记录支付渠道返回的金额
     */
    @TableField("paid_amount")
    private BigDecimal paidAmount;

    /**
     * 订单取消原因，由用户、商家或系统取消时填写
     */
    @TableField("cancel_reason")
    private String cancelReason;

    /**
     * 支付成功时间，未支付时为空
     */
    @TableField("paid_time")
    private LocalDateTime paidTime;

    /**
     * 订单完成时间，用于统计履约时长和销量
     */
    @TableField("completed_time")
    private LocalDateTime completedTime;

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

    public String getOrderNo() {
        return orderNo;
    }

    public void setOrderNo(String orderNo) {
        this.orderNo = orderNo;
    }

    public Long getUserId() {
        return userId;
    }

    public void setUserId(Long userId) {
        this.userId = userId;
    }

    public Long getShopId() {
        return shopId;
    }

    public void setShopId(Long shopId) {
        this.shopId = shopId;
    }

    public Long getAddressId() {
        return addressId;
    }

    public void setAddressId(Long addressId) {
        this.addressId = addressId;
    }

    public String getReceiverName() {
        return receiverName;
    }

    public void setReceiverName(String receiverName) {
        this.receiverName = receiverName;
    }

    public String getReceiverPhone() {
        return receiverPhone;
    }

    public void setReceiverPhone(String receiverPhone) {
        this.receiverPhone = receiverPhone;
    }

    public String getReceiverAddress() {
        return receiverAddress;
    }

    public void setReceiverAddress(String receiverAddress) {
        this.receiverAddress = receiverAddress;
    }

    public Integer getOrderStatus() {
        return orderStatus;
    }

    public void setOrderStatus(Integer orderStatus) {
        this.orderStatus = orderStatus;
    }

    public Integer getPayStatus() {
        return payStatus;
    }

    public void setPayStatus(Integer payStatus) {
        this.payStatus = payStatus;
    }

    public Integer getDeliveryType() {
        return deliveryType;
    }

    public void setDeliveryType(Integer deliveryType) {
        this.deliveryType = deliveryType;
    }

    public String getRemark() {
        return remark;
    }

    public void setRemark(String remark) {
        this.remark = remark;
    }

    public BigDecimal getDishAmount() {
        return dishAmount;
    }

    public void setDishAmount(BigDecimal dishAmount) {
        this.dishAmount = dishAmount;
    }

    public BigDecimal getPackingAmount() {
        return packingAmount;
    }

    public void setPackingAmount(BigDecimal packingAmount) {
        this.packingAmount = packingAmount;
    }

    public BigDecimal getDeliveryFee() {
        return deliveryFee;
    }

    public void setDeliveryFee(BigDecimal deliveryFee) {
        this.deliveryFee = deliveryFee;
    }

    public BigDecimal getDiscountAmount() {
        return discountAmount;
    }

    public void setDiscountAmount(BigDecimal discountAmount) {
        this.discountAmount = discountAmount;
    }

    public BigDecimal getTotalAmount() {
        return totalAmount;
    }

    public void setTotalAmount(BigDecimal totalAmount) {
        this.totalAmount = totalAmount;
    }

    public BigDecimal getPaidAmount() {
        return paidAmount;
    }

    public void setPaidAmount(BigDecimal paidAmount) {
        this.paidAmount = paidAmount;
    }

    public String getCancelReason() {
        return cancelReason;
    }

    public void setCancelReason(String cancelReason) {
        this.cancelReason = cancelReason;
    }

    public LocalDateTime getPaidTime() {
        return paidTime;
    }

    public void setPaidTime(LocalDateTime paidTime) {
        this.paidTime = paidTime;
    }

    public LocalDateTime getCompletedTime() {
        return completedTime;
    }

    public void setCompletedTime(LocalDateTime completedTime) {
        this.completedTime = completedTime;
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
