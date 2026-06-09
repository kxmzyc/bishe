package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 认领申请表，记录失主对拾物信息发起的认领流程
 */
@TableName("claim_application")
public class ClaimApplication {

    /**
     * 认领申请主键ID，系统内部唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 被认领的拾物信息ID
     */
    @TableField("found_item_id")
    private Long foundItemId;

    /**
     * 申请认领的用户ID
     */
    @TableField("applicant_id")
    private Long applicantId;

    /**
     * 处理认领申请的发布人或管理员用户ID
     */
    @TableField("handler_id")
    private Long handlerId;

    /**
     * 认领理由，描述为什么该物品属于申请人
     */
    @TableField("claim_reason")
    private String claimReason;

    /**
     * 证明信息，如物品细节、照片、证件后四位等
     */
    @TableField("proof_description")
    private String proofDescription;

    /**
     * 申请人联系电话，便于发布人核实
     */
    @TableField("contact_phone")
    private String contactPhone;

    /**
     * 申请状态：1待审核，2通过，3驳回，4取消，5已完成交接
     */
    @TableField("status")
    private Integer status;

    /**
     * 审核处理备注，记录通过或驳回原因
     */
    @TableField("handle_remark")
    private String handleRemark;

    /**
     * 审核处理时间
     */
    @TableField("handle_time")
    private LocalDateTime handleTime;

    /**
     * 物品实际归还时间
     */
    @TableField("return_time")
    private LocalDateTime returnTime;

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

    public Long getFoundItemId() {
        return foundItemId;
    }

    public void setFoundItemId(Long foundItemId) {
        this.foundItemId = foundItemId;
    }

    public Long getApplicantId() {
        return applicantId;
    }

    public void setApplicantId(Long applicantId) {
        this.applicantId = applicantId;
    }

    public Long getHandlerId() {
        return handlerId;
    }

    public void setHandlerId(Long handlerId) {
        this.handlerId = handlerId;
    }

    public String getClaimReason() {
        return claimReason;
    }

    public void setClaimReason(String claimReason) {
        this.claimReason = claimReason;
    }

    public String getProofDescription() {
        return proofDescription;
    }

    public void setProofDescription(String proofDescription) {
        this.proofDescription = proofDescription;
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

    public String getHandleRemark() {
        return handleRemark;
    }

    public void setHandleRemark(String handleRemark) {
        this.handleRemark = handleRemark;
    }

    public LocalDateTime getHandleTime() {
        return handleTime;
    }

    public void setHandleTime(LocalDateTime handleTime) {
        this.handleTime = handleTime;
    }

    public LocalDateTime getReturnTime() {
        return returnTime;
    }

    public void setReturnTime(LocalDateTime returnTime) {
        this.returnTime = returnTime;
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
