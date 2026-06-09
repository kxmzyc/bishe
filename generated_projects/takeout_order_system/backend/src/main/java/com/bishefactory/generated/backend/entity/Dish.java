package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 菜品表，存储店铺可售卖菜品、价格、库存和上下架状态
 */
@TableName("dish")
public class Dish {

    /**
     * 菜品主键ID，菜品的唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 所属店铺ID，关联shop.id，表示菜品属于哪个店铺
     */
    @TableField("shop_id")
    private Long shopId;

    /**
     * 所属分类ID，关联dish_category.id，表示菜品所在分类
     */
    @TableField("category_id")
    private Long categoryId;

    /**
     * 菜品名称，用于前端展示、搜索和订单明细
     */
    @TableField("dish_name")
    private String dishName;

    /**
     * 菜品描述，说明口味、食材、规格等信息
     */
    @TableField("dish_description")
    private String dishDescription;

    /**
     * 菜品图片地址，用于菜单页面展示
     */
    @TableField("dish_image")
    private String dishImage;

    /**
     * 菜品销售单价，单位元，下单时写入订单明细快照
     */
    @TableField("price")
    private BigDecimal price;

    /**
     * 菜品原价，存在促销时用于展示划线价
     */
    @TableField("original_price")
    private BigDecimal originalPrice;

    /**
     * 库存数量，适用于限量商品，普通菜品可设置较大值
     */
    @TableField("stock_quantity")
    private Integer stockQuantity;

    /**
     * 菜品累计销量，用于热销排序和统计
     */
    @TableField("sales_count")
    private Integer salesCount;

    /**
     * 单份打包费，下单时按购买数量计入订单金额
     */
    @TableField("packing_fee")
    private BigDecimal packingFee;

    /**
     * 口味标签，例如微辣、清淡、甜口，用于筛选和展示
     */
    @TableField("taste_tag")
    private String tasteTag;

    /**
     * 排序值，数值越小越靠前展示
     */
    @TableField("sort_order")
    private Integer sortOrder;

    /**
     * 菜品状态：0下架，1上架，2售罄
     */
    @TableField("dish_status")
    private Integer dishStatus;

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

    public Long getShopId() {
        return shopId;
    }

    public void setShopId(Long shopId) {
        this.shopId = shopId;
    }

    public Long getCategoryId() {
        return categoryId;
    }

    public void setCategoryId(Long categoryId) {
        this.categoryId = categoryId;
    }

    public String getDishName() {
        return dishName;
    }

    public void setDishName(String dishName) {
        this.dishName = dishName;
    }

    public String getDishDescription() {
        return dishDescription;
    }

    public void setDishDescription(String dishDescription) {
        this.dishDescription = dishDescription;
    }

    public String getDishImage() {
        return dishImage;
    }

    public void setDishImage(String dishImage) {
        this.dishImage = dishImage;
    }

    public BigDecimal getPrice() {
        return price;
    }

    public void setPrice(BigDecimal price) {
        this.price = price;
    }

    public BigDecimal getOriginalPrice() {
        return originalPrice;
    }

    public void setOriginalPrice(BigDecimal originalPrice) {
        this.originalPrice = originalPrice;
    }

    public Integer getStockQuantity() {
        return stockQuantity;
    }

    public void setStockQuantity(Integer stockQuantity) {
        this.stockQuantity = stockQuantity;
    }

    public Integer getSalesCount() {
        return salesCount;
    }

    public void setSalesCount(Integer salesCount) {
        this.salesCount = salesCount;
    }

    public BigDecimal getPackingFee() {
        return packingFee;
    }

    public void setPackingFee(BigDecimal packingFee) {
        this.packingFee = packingFee;
    }

    public String getTasteTag() {
        return tasteTag;
    }

    public void setTasteTag(String tasteTag) {
        this.tasteTag = tasteTag;
    }

    public Integer getSortOrder() {
        return sortOrder;
    }

    public void setSortOrder(Integer sortOrder) {
        this.sortOrder = sortOrder;
    }

    public Integer getDishStatus() {
        return dishStatus;
    }

    public void setDishStatus(Integer dishStatus) {
        this.dishStatus = dishStatus;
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
