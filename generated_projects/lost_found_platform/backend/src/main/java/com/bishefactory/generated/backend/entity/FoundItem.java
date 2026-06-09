package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 拾物发布表，存储用户拾到物品的招领信息
 */
@TableName("found_item")
public class FoundItem {

    /**
     * 拾物信息主键ID，系统内部唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 发布拾物信息的用户ID
     */
    @TableField("publisher_id")
    private Long publisherId;

    /**
     * 物品分类ID
     */
    @TableField("category_id")
    private Long categoryId;

    /**
     * 拾到地点ID
     */
    @TableField("location_id")
    private Long locationId;

    /**
     * 拾物标题，用于列表展示和检索
     */
    @TableField("title")
    private String title;

    /**
     * 拾到物品名称，如校园卡、耳机、钥匙
     */
    @TableField("item_name")
    private String itemName;

    /**
     * 物品主要颜色，如黑色、白色、红色
     */
    @TableField("item_color")
    private String itemColor;

    /**
     * 物品品牌或显著标识，如小米、Apple
     */
    @TableField("brand")
    private String brand;

    /**
     * 拾到物品的时间
     */
    @TableField("found_time")
    private LocalDateTime foundTime;

    /**
     * 拾到物品详细描述，包括外观、特征、拾取环境等
     */
    @TableField("detail_description")
    private String detailDescription;

    /**
     * 当前保管地点，如保卫处、宿管站、发布人处
     */
    @TableField("storage_location")
    private String storageLocation;

    /**
     * 联系人姓名，默认可取发布人真实姓名
     */
    @TableField("contact_name")
    private String contactName;

    /**
     * 联系人手机号，用于失主联系
     */
    @TableField("contact_phone")
    private String contactPhone;

    /**
     * 拾物状态：1待认领，2认领审核中，3已归还，4已关闭，5待审核，6审核不通过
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

    public LocalDateTime getFoundTime() {
        return foundTime;
    }

    public void setFoundTime(LocalDateTime foundTime) {
        this.foundTime = foundTime;
    }

    public String getDetailDescription() {
        return detailDescription;
    }

    public void setDetailDescription(String detailDescription) {
        this.detailDescription = detailDescription;
    }

    public String getStorageLocation() {
        return storageLocation;
    }

    public void setStorageLocation(String storageLocation) {
        this.storageLocation = storageLocation;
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
