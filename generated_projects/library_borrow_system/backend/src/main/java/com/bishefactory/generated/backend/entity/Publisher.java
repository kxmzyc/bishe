package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 出版社表，存储图书出版社的基础信息
 */
@TableName("publisher")
public class Publisher {

    /**
     * 出版社主键ID，唯一标识一个出版社
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 出版社名称，例如人民邮电出版社，用于图书信息展示
     */
    @TableField("publisher_name")
    private String publisherName;

    /**
     * 出版社联系人姓名，可用于采购或馆藏维护联系
     */
    @TableField("contact_person")
    private String contactPerson;

    /**
     * 出版社联系电话，可为空
     */
    @TableField("contact_phone")
    private String contactPhone;

    /**
     * 出版社地址，可用于基础资料记录
     */
    @TableField("address")
    private String address;

    /**
     * 出版社状态：0停用，1启用
     */
    @TableField("status")
    private Integer status;

    /**
     * 创建时间，记录出版社资料首次创建时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录出版社资料最近一次修改时间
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

    public String getPublisherName() {
        return publisherName;
    }

    public void setPublisherName(String publisherName) {
        this.publisherName = publisherName;
    }

    public String getContactPerson() {
        return contactPerson;
    }

    public void setContactPerson(String contactPerson) {
        this.contactPerson = contactPerson;
    }

    public String getContactPhone() {
        return contactPhone;
    }

    public void setContactPhone(String contactPhone) {
        this.contactPhone = contactPhone;
    }

    public String getAddress() {
        return address;
    }

    public void setAddress(String address) {
        this.address = address;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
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
