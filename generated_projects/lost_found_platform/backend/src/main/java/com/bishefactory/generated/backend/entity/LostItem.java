package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 失物发布表，存储用户丢失物品的寻物信息
 */
@TableName("lost_item")
public class LostItem {

    /**
     * 失物信息主键ID，系统内部唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 发布失物信息的用户ID
     */
    @TableField("publisher_id")
    private Long publisherId;

    /**
     * 物品分类ID
     */
    @TableField("category_id")
    private Long categoryId;

    /**
     * 疑似丢失地点ID
     */
    @TableField("location_id")
    private Long locationId;

    /**
     * 失物标题，用于列表展示和检索
     */
    @TableField("title")
    private String title;

    /**
     * 丢失物品名称，如校园卡、黑色雨伞
     */
    @TableField("item_name")
    private String itemName;

    /**
     * 物品主要颜色，如黑色、蓝色、银色
     */
    @TableField("item_color")
    private String itemColor;

    /**
     * 物品品牌或显著标识，如Apple、得力
     */
    @TableField("brand")
    private String brand;

    /**
     * 物品丢失时间或估计丢失时间
     */
    @TableField("lost_time")
    private LocalDateTime lostTime;

    /**
     * 丢失物品详细描述，包括外观、特征、包装等
     */
    @TableField("detail_description")
    private String detailDescription;

    /**
     * 联系人姓名，默认可取发布人真实姓名
     */
    @TableField("contact_name")
    private String contactName;

    /**
     * 联系人手机号，用于拾到者联系
     */
    @TableField("contact_phone")
    private String contactPhone;

    /**
     * 酬谢金额，0表示无酬谢
     */
    @TableField("reward_amount")
    private BigDecimal rewardAmount;

    /**
     * 失物状态：1寻找中，2已找回，3已关闭，4待审核，5审核不通过
     */
    @TableField("status")
    private Integer status;

    /**
     * 浏览次数，用于热度统计
     */
    @TableField("view_count")
    private Integer viewCount;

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

    public Long getPublisherId() {
        return publisherId;
    }

    public void setPublisherId(Long publisherId) {
        this.publisherId = publisherId;
    }

    public Long getCategoryId() {
        return categoryId;
    }

    public void setCategoryId(Long categoryId) {
        this.categoryId = categoryId;
    }

    public Long getLocationId() {
        return locationId;
    }

    public void setLocationId(Long locationId) {
        this.locationId = locationId;
    }

    public String getTitle() {
        return title;
    }

    public void setTitle(String title) {
        this.title = title;
    }

    public String getItemName() {
        return itemName;
    }

    public void setItemName(String itemName) {
        this.itemName = itemName;
    }

    public String getItemColor() {
        return itemColor;
    }

    public void setItemColor(String itemColor) {
        this.itemColor = itemColor;
    }

    public String getBrand() {
        return brand;
    }

    public void setBrand(String brand) {
        this.brand = brand;
    }

    public LocalDateTime getLostTime() {
        return lostTime;
    }

    public void setLostTime(LocalDateTime lostTime) {
        this.lostTime = lostTime;
    }

    public String getDetailDescription() {
        return detailDescription;
    }

    public void setDetailDescription(String detailDescription) {
        this.detailDescription = detailDescription;
    }

    public String getContactName() {
        return contactName;
    }

    public void setContactName(String contactName) {
        this.contactName = contactName;
    }

    public String getContactPhone() {
        return contactPhone;
    }

    public void setContactPhone(String contactPhone) {
        this.contactPhone = contactPhone;
    }

    public BigDecimal getRewardAmount() {
        return rewardAmount;
    }

    public void setRewardAmount(BigDecimal rewardAmount) {
        this.rewardAmount = rewardAmount;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
    }

    public Integer getViewCount() {
        return viewCount;
    }

    public void setViewCount(Integer viewCount) {
        this.viewCount = viewCount;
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
