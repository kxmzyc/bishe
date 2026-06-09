package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 店铺表，存储外卖商家基础信息、营业状态和配送配置
 */
@TableName("shop")
public class Shop {

    /**
     * 店铺主键ID，外卖商家的唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 店铺负责人用户ID，关联sys_user.id，角色通常为商家管理员
     */
    @TableField("owner_user_id")
    private Long ownerUserId;

    /**
     * 店铺名称，用于前端列表、搜索和订单展示
     */
    @TableField("shop_name")
    private String shopName;

    /**
     * 店铺Logo图片地址，用于首页和店铺详情展示
     */
    @TableField("shop_logo")
    private String shopLogo;

    /**
     * 店铺公告，例如营业说明、优惠信息或临时通知
     */
    @TableField("shop_notice")
    private String shopNotice;

    /**
     * 店铺联系电话，用于用户咨询和平台联系商家
     */
    @TableField("contact_phone")
    private String contactPhone;

    /**
     * 店铺所在省份
     */
    @TableField("province")
    private String province;

    /**
     * 店铺所在城市
     */
    @TableField("city")
    private String city;

    /**
     * 店铺所在区县
     */
    @TableField("district")
    private String district;

    /**
     * 店铺详细地址，用于配送距离计算和后台管理
     */
    @TableField("detail_address")
    private String detailAddress;

    /**
     * 店铺经度，用于地图定位和配送范围计算
     */
    @TableField("longitude")
    private BigDecimal longitude;

    /**
     * 店铺纬度，用于地图定位和配送范围计算
     */
    @TableField("latitude")
    private BigDecimal latitude;

    /**
     * 每日营业开始时间，例如09:00:00
     */
    @TableField("business_start_time")
    private LocalDateTime businessStartTime;

    /**
     * 每日营业结束时间，例如22:00:00
     */
    @TableField("business_end_time")
    private LocalDateTime businessEndTime;

    /**
     * 起送金额，订单商品金额达到该值才允许提交
     */
    @TableField("minimum_order_amount")
    private BigDecimal minimumOrderAmount;

    /**
     * 基础配送费，下单时计入订单总金额
     */
    @TableField("delivery_fee")
    private BigDecimal deliveryFee;

    /**
     * 店铺平均评分，来源于用户评价统计，满分5分
     */
    @TableField("average_score")
    private BigDecimal averageScore;

    /**
     * 店铺月销量，用于前端排序和展示
     */
    @TableField("monthly_sales")
    private Integer monthlySales;

    /**
     * 店铺状态：0停业，1营业，2休息，3审核中
     */
    @TableField("shop_status")
    private Integer shopStatus;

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

    public Long getOwnerUserId() {
        return ownerUserId;
    }

    public void setOwnerUserId(Long ownerUserId) {
        this.ownerUserId = ownerUserId;
    }

    public String getShopName() {
        return shopName;
    }

    public void setShopName(String shopName) {
        this.shopName = shopName;
    }

    public String getShopLogo() {
        return shopLogo;
    }

    public void setShopLogo(String shopLogo) {
        this.shopLogo = shopLogo;
    }

    public String getShopNotice() {
        return shopNotice;
    }

    public void setShopNotice(String shopNotice) {
        this.shopNotice = shopNotice;
    }

    public String getContactPhone() {
        return contactPhone;
    }

    public void setContactPhone(String contactPhone) {
        this.contactPhone = contactPhone;
    }

    public String getProvince() {
        return province;
    }

    public void setProvince(String province) {
        this.province = province;
    }

    public String getCity() {
        return city;
    }

    public void setCity(String city) {
        this.city = city;
    }

    public String getDistrict() {
        return district;
    }

    public void setDistrict(String district) {
        this.district = district;
    }

    public String getDetailAddress() {
        return detailAddress;
    }

    public void setDetailAddress(String detailAddress) {
        this.detailAddress = detailAddress;
    }

    public BigDecimal getLongitude() {
        return longitude;
    }

    public void setLongitude(BigDecimal longitude) {
        this.longitude = longitude;
    }

    public BigDecimal getLatitude() {
        return latitude;
    }

    public void setLatitude(BigDecimal latitude) {
        this.latitude = latitude;
    }

    public LocalDateTime getBusinessStartTime() {
        return businessStartTime;
    }

    public void setBusinessStartTime(LocalDateTime businessStartTime) {
        this.businessStartTime = businessStartTime;
    }

    public LocalDateTime getBusinessEndTime() {
        return businessEndTime;
    }

    public void setBusinessEndTime(LocalDateTime businessEndTime) {
        this.businessEndTime = businessEndTime;
    }

    public BigDecimal getMinimumOrderAmount() {
        return minimumOrderAmount;
    }

    public void setMinimumOrderAmount(BigDecimal minimumOrderAmount) {
        this.minimumOrderAmount = minimumOrderAmount;
    }

    public BigDecimal getDeliveryFee() {
        return deliveryFee;
    }

    public void setDeliveryFee(BigDecimal deliveryFee) {
        this.deliveryFee = deliveryFee;
    }

    public BigDecimal getAverageScore() {
        return averageScore;
    }

    public void setAverageScore(BigDecimal averageScore) {
        this.averageScore = averageScore;
    }

    public Integer getMonthlySales() {
        return monthlySales;
    }

    public void setMonthlySales(Integer monthlySales) {
        this.monthlySales = monthlySales;
    }

    public Integer getShopStatus() {
        return shopStatus;
    }

    public void setShopStatus(Integer shopStatus) {
        this.shopStatus = shopStatus;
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
