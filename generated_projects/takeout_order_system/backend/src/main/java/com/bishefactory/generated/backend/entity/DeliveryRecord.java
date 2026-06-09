package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 配送记录表，存储订单从分配骑手到送达的配送过程信息
 */
@TableName("delivery_record")
public class DeliveryRecord {

    /**
     * 配送记录主键ID，订单配送过程的唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 订单ID，关联order_info.id，一个配送订单对应一条配送记录
     */
    @TableField("order_id")
    private Long orderId;

    /**
     * 配送员用户ID，关联sys_user.id，未分配配送员时为空
     */
    @TableField("rider_user_id")
    private Long riderUserId;

    /**
     * 配送状态：0待分配，1已接单，2取餐中，3配送中，4已送达，5配送取消
     */
    @TableField("delivery_status")
    private Integer deliveryStatus;

    /**
     * 取餐码，用于骑手到店取餐核验
     */
    @TableField("pickup_code")
    private String pickupCode;

    /**
     * 预计送达时间，用于前端展示和超时判断
     */
    @TableField("expected_delivery_time")
    private LocalDateTime expectedDeliveryTime;

    /**
     * 配送员接单或系统分配时间
     */
    @TableField("assigned_time")
    private LocalDateTime assignedTime;

    /**
     * 骑手取餐时间
     */
    @TableField("pickup_time")
    private LocalDateTime pickupTime;

    /**
     * 订单实际送达时间
     */
    @TableField("delivered_time")
    private LocalDateTime deliveredTime;

    /**
     * 配送距离，单位公里，用于配送费计算和履约分析
     */
    @TableField("delivery_distance")
    private BigDecimal deliveryDistance;

    /**
     * 配送备注，例如无法联系用户、已放门口
     */
    @TableField("rider_remark")
    private String riderRemark;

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

    public Long getRiderUserId() {
        return riderUserId;
    }

    public void setRiderUserId(Long riderUserId) {
        this.riderUserId = riderUserId;
    }

    public Integer getDeliveryStatus() {
        return deliveryStatus;
    }

    public void setDeliveryStatus(Integer deliveryStatus) {
        this.deliveryStatus = deliveryStatus;
    }

    public String getPickupCode() {
        return pickupCode;
    }

    public void setPickupCode(String pickupCode) {
        this.pickupCode = pickupCode;
    }

    public LocalDateTime getExpectedDeliveryTime() {
        return expectedDeliveryTime;
    }

    public void setExpectedDeliveryTime(LocalDateTime expectedDeliveryTime) {
        this.expectedDeliveryTime = expectedDeliveryTime;
    }

    public LocalDateTime getAssignedTime() {
        return assignedTime;
    }

    public void setAssignedTime(LocalDateTime assignedTime) {
        this.assignedTime = assignedTime;
    }

    public LocalDateTime getPickupTime() {
        return pickupTime;
    }

    public void setPickupTime(LocalDateTime pickupTime) {
        this.pickupTime = pickupTime;
    }

    public LocalDateTime getDeliveredTime() {
        return deliveredTime;
    }

    public void setDeliveredTime(LocalDateTime deliveredTime) {
        this.deliveredTime = deliveredTime;
    }

    public BigDecimal getDeliveryDistance() {
        return deliveryDistance;
    }

    public void setDeliveryDistance(BigDecimal deliveryDistance) {
        this.deliveryDistance = deliveryDistance;
    }

    public String getRiderRemark() {
        return riderRemark;
    }

    public void setRiderRemark(String riderRemark) {
        this.riderRemark = riderRemark;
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
