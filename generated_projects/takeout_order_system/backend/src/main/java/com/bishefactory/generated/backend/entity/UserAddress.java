package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 用户收货地址表，存储顾客下单时可选择的配送地址
 */
@TableName("user_address")
public class UserAddress {

    /**
     * 收货地址主键ID，用户地址的唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 所属用户ID，关联sys_user.id，表示该地址属于哪个顾客
     */
    @TableField("user_id")
    private Long userId;

    /**
     * 收货人姓名，下单时用于配送联系
     */
    @TableField("receiver_name")
    private String receiverName;

    /**
     * 收货人手机号，下单时用于骑手联系
     */
    @TableField("receiver_phone")
    private String receiverPhone;

    /**
     * 省份名称，例如广东省
     */
    @TableField("province")
    private String province;

    /**
     * 城市名称，例如广州市
     */
    @TableField("city")
    private String city;

    /**
     * 区县名称，例如天河区
     */
    @TableField("district")
    private String district;

    /**
     * 详细地址，例如街道、门牌号、宿舍楼和房间号
     */
    @TableField("detail_address")
    private String detailAddress;

    /**
     * 地址经度，用于距离计算和地图定位
     */
    @TableField("longitude")
    private BigDecimal longitude;

    /**
     * 地址纬度，用于距离计算和地图定位
     */
    @TableField("latitude")
    private BigDecimal latitude;

    /**
     * 是否默认地址：0否，1是，同一用户通常只有一个默认地址
     */
    @TableField("is_default")
    private Integer isDefault;

    /**
     * 地址标签，例如家、公司、学校，便于用户识别
     */
    @TableField("address_tag")
    private String addressTag;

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

    public Long getUserId() {
        return userId;
    }

    public void setUserId(Long userId) {
        this.userId = userId;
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

    public Integer getIsDefault() {
        return isDefault;
    }

    public void setIsDefault(Integer isDefault) {
        this.isDefault = isDefault;
    }

    public String getAddressTag() {
        return addressTag;
    }

    public void setAddressTag(String addressTag) {
        this.addressTag = addressTag;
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
