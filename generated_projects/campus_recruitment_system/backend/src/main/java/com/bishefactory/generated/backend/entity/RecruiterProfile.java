package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 企业招聘人员表，保存企业HR联系人及其所属企业关系
 */
@TableName("recruiter_profile")
public class RecruiterProfile {

    /**
     * 招聘人员档案主键ID
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 招聘人员用户ID，关联sys_user.id
     */
    @TableField("user_id")
    private Long userId;

    /**
     * 所属企业ID，关联enterprise_profile.id
     */
    @TableField("enterprise_id")
    private Long enterpriseId;

    /**
     * 招聘人员职务，如HR经理、招聘专员
     */
    @TableField("position_title")
    private String positionTitle;

    /**
     * 招聘联系人姓名
     */
    @TableField("contact_name")
    private String contactName;

    /**
     * 招聘联系人手机号码
     */
    @TableField("contact_mobile")
    private String contactMobile;

    /**
     * 招聘联系人邮箱
     */
    @TableField("contact_email")
    private String contactEmail;

    /**
     * 是否为企业主联系人：0-否，1-是
     */
    @TableField("is_primary_contact")
    private Integer isPrimaryContact;

    /**
     * 招聘人员状态：0-停用，1-启用
     */
    @TableField("status")
    private Integer status;

    /**
     * 创建时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间
     */
    @TableField("update_time")
    private LocalDateTime updateTime;

    /**
     * 逻辑删除标识：0-未删除，1-已删除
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

    public Long getEnterpriseId() {
        return enterpriseId;
    }

    public void setEnterpriseId(Long enterpriseId) {
        this.enterpriseId = enterpriseId;
    }

    public String getPositionTitle() {
        return positionTitle;
    }

    public void setPositionTitle(String positionTitle) {
        this.positionTitle = positionTitle;
    }

    public String getContactName() {
        return contactName;
    }

    public void setContactName(String contactName) {
        this.contactName = contactName;
    }

    public String getContactMobile() {
        return contactMobile;
    }

    public void setContactMobile(String contactMobile) {
        this.contactMobile = contactMobile;
    }

    public String getContactEmail() {
        return contactEmail;
    }

    public void setContactEmail(String contactEmail) {
        this.contactEmail = contactEmail;
    }

    public Integer getIsPrimaryContact() {
        return isPrimaryContact;
    }

    public void setIsPrimaryContact(Integer isPrimaryContact) {
        this.isPrimaryContact = isPrimaryContact;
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
