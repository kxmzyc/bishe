package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 招聘会企业报名表，记录企业报名招聘会、审核状态和展位分配信息
 */
@TableName("job_fair_registration")
public class JobFairRegistration {

    /**
     * 招聘会报名主键ID
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 招聘会ID，关联job_fair.id
     */
    @TableField("fair_id")
    private Long fairId;

    /**
     * 报名企业ID，关联enterprise_profile.id
     */
    @TableField("enterprise_id")
    private Long enterpriseId;

    /**
     * 报名联系人ID，关联recruiter_profile.id
     */
    @TableField("recruiter_id")
    private Long recruiterId;

    /**
     * 展位号，线下招聘会审核通过后分配
     */
    @TableField("booth_no")
    private String boothNo;

    /**
     * 参会方式：1-线下展位，2-线上直播，3-线上简历接收
     */
    @TableField("join_type")
    private Integer joinType;

    /**
     * 本次招聘会拟发布或关联的岗位数量
     */
    @TableField("applied_job_count")
    private Integer appliedJobCount;

    /**
     * 报名审核状态：0-待审核，1-审核通过，2-审核拒绝，3-企业取消
     */
    @TableField("audit_status")
    private Integer auditStatus;

    /**
     * 报名审核备注，说明通过、拒绝或取消原因
     */
    @TableField("audit_remark")
    private String auditRemark;

    /**
     * 报名审核时间
     */
    @TableField("audit_time")
    private LocalDateTime auditTime;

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

    public Long getFairId() {
        return fairId;
    }

    public void setFairId(Long fairId) {
        this.fairId = fairId;
    }

    public Long getEnterpriseId() {
        return enterpriseId;
    }

    public void setEnterpriseId(Long enterpriseId) {
        this.enterpriseId = enterpriseId;
    }

    public Long getRecruiterId() {
        return recruiterId;
    }

    public void setRecruiterId(Long recruiterId) {
        this.recruiterId = recruiterId;
    }

    public String getBoothNo() {
        return boothNo;
    }

    public void setBoothNo(String boothNo) {
        this.boothNo = boothNo;
    }

    public Integer getJoinType() {
        return joinType;
    }

    public void setJoinType(Integer joinType) {
        this.joinType = joinType;
    }

    public Integer getAppliedJobCount() {
        return appliedJobCount;
    }

    public void setAppliedJobCount(Integer appliedJobCount) {
        this.appliedJobCount = appliedJobCount;
    }

    public Integer getAuditStatus() {
        return auditStatus;
    }

    public void setAuditStatus(Integer auditStatus) {
        this.auditStatus = auditStatus;
    }

    public String getAuditRemark() {
        return auditRemark;
    }

    public void setAuditRemark(String auditRemark) {
        this.auditRemark = auditRemark;
    }

    public LocalDateTime getAuditTime() {
        return auditTime;
    }

    public void setAuditTime(LocalDateTime auditTime) {
        this.auditTime = auditTime;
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
