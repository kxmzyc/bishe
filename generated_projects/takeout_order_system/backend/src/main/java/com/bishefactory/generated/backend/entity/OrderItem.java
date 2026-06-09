package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 订单明细表，存储订单包含的菜品快照、数量和小计金额
 */
@TableName("order_item")
public class OrderItem {

    /**
     * 订单明细主键ID，订单中单个菜品行的唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 所属订单ID，关联order_info.id
     */
    @TableField("order_id")
    private Long orderId;

    /**
     * 菜品ID，关联dish.id，允许为空以兼容菜品被删除后的历史订单
     */
    @TableField("dish_id")
    private Long dishId;

    /**
     * 菜品名称快照，下单时从菜品表复制
     */
    @TableField("dish_name")
    private String dishName;

    /**
     * 菜品图片快照，下单时从菜品表复制
     */
    @TableField("dish_image")
    private String dishImage;

    /**
     * 下单时菜品单价快照，避免后续改价影响历史订单
     */
    @TableField("unit_price")
    private BigDecimal unitPrice;

    /**
     * 下单时单份打包费快照
     */
    @TableField("packing_fee")
    private BigDecimal packingFee;

    /**
     * 购买数量，必须大于0
     */
    @TableField("quantity")
    private Integer quantity;

    /**
     * 该明细菜品小计金额，通常为unit_price乘以quantity
     */
    @TableField("item_amount")
    private BigDecimal itemAmount;

    /**
     * 该菜品备注，例如少盐、不要辣椒
     */
    @TableField("item_remark")
    private String itemRemark;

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

    public Long getDishId() {
        return dishId;
    }

    public void setDishId(Long dishId) {
        this.dishId = dishId;
    }

    public String getDishName() {
        return dishName;
    }

    public void setDishName(String dishName) {
        this.dishName = dishName;
    }

    public String getDishImage() {
        return dishImage;
    }

    public void setDishImage(String dishImage) {
        this.dishImage = dishImage;
    }

    public BigDecimal getUnitPrice() {
        return unitPrice;
    }

    public void setUnitPrice(BigDecimal unitPrice) {
        this.unitPrice = unitPrice;
    }

    public BigDecimal getPackingFee() {
        return packingFee;
    }

    public void setPackingFee(BigDecimal packingFee) {
        this.packingFee = packingFee;
    }

    public Integer getQuantity() {
        return quantity;
    }

    public void setQuantity(Integer quantity) {
        this.quantity = quantity;
    }

    public BigDecimal getItemAmount() {
        return itemAmount;
    }

    public void setItemAmount(BigDecimal itemAmount) {
        this.itemAmount = itemAmount;
    }

    public String getItemRemark() {
        return itemRemark;
    }

    public void setItemRemark(String itemRemark) {
        this.itemRemark = itemRemark;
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
