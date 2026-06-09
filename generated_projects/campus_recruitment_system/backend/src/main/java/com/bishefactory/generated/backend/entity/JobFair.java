package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 招聘会表，保存学校组织的线上线下招聘会和宣讲会信息
 */
@TableName("job_fair")
public class JobFair {

    /**
     * 招聘会主键ID
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 组织者用户ID，关联sys_user.id，通常为就业老师或管理员
     */
    @TableField("organizer_id")
    private Long organizerId;

    /**
     * 招聘会名称，如2025届春季校园双选会
     */
    @TableField("fair_name")
    private String fairName;

    /**
     * 招聘会类型：1-线下招聘会，2-线上招聘会，3-宣讲会
     */
    @TableField("fair_type")
    private Integer fairType;

    /**
     * 招聘会开始时间
     */
    @TableField("start_time")
    private LocalDateTime startTime;

    /**
     * 招聘会结束时间
     */
    @TableField("end_time")
    private LocalDateTime endTime;

    /**
     * 招聘会地点或线上会议入口
     */
    @TableField("location")
    private String location;

    /**
     * 企业报名上限，0表示不限制
     */
    @TableField("max_enterprise_count")
    private Integer maxEnterpriseCount;

    /**
     * 招聘会介绍，说明活动背景、参会要求和注意事项
     */
    @TableField("description")
    private String description;

    /**
     * 企业报名截止时间
     */
    @TableField("registration_deadline")
    private LocalDateTime registrationDeadline;

    /**
     * 招聘会状态：0-筹备中，1-报名中，2-进行中，3-已结束，4-已取消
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

    public Long getOrganizerId() {
        return organizerId;
    }

    public void setOrganizerId(Long organizerId) {
        this.organizerId = organizerId;
    }

    public String getFairName() {
        return fairName;
    }

    public void setFairName(String fairName) {
        this.fairName = fairName;
    }

    public Integer getFairType() {
        return fairType;
    }

    public void setFairType(Integer fairType) {
        this.fairType = fairType;
    }

    public LocalDateTime getStartTime() {
        return startTime;
    }

    public void setStartTime(LocalDateTime startTime) {
        this.startTime = startTime;
    }

    public LocalDateTime getEndTime() {
        return endTime;
    }

    public void setEndTime(LocalDateTime endTime) {
        this.endTime = endTime;
    }

    public String getLocation() {
        return location;
    }

    public void setLocation(String location) {
        this.location = location;
    }

    public Integer getMaxEnterpriseCount() {
        return maxEnterpriseCount;
    }

    public void setMaxEnterpriseCount(Integer maxEnterpriseCount) {
        this.maxEnterpriseCount = maxEnterpriseCount;
    }

    public String getDescription() {
        return description;
    }

    public void setDescription(String description) {
        this.description = description;
    }

    public LocalDateTime getRegistrationDeadline() {
        return registrationDeadline;
    }

    public void setRegistrationDeadline(LocalDateTime registrationDeadline) {
        this.registrationDeadline = registrationDeadline;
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
