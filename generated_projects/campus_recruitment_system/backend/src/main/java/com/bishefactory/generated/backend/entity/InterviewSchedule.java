package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 面试安排表，记录企业对学生投递岗位后的面试时间、方式和结果
 */
@TableName("interview_schedule")
public class InterviewSchedule {

    /**
     * 面试安排主键ID
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 投递记录ID，关联job_application.id
     */
    @TableField("application_id")
    private Long applicationId;

    /**
     * 面试官或招聘人员用户ID，关联sys_user.id，可为空表示暂未指定
     */
    @TableField("interviewer_id")
    private Long interviewerId;

    /**
     * 面试轮次：1-一面，2-二面，3-三面，4-终面
     */
    @TableField("interview_round")
    private Integer interviewRound;

    /**
     * 面试方式：1-线上，2-线下，3-电话
     */
    @TableField("interview_type")
    private Integer interviewType;

    /**
     * 面试开始时间
     */
    @TableField("start_time")
    private LocalDateTime startTime;

    /**
     * 面试结束时间
     */
    @TableField("end_time")
    private LocalDateTime endTime;

    /**
     * 面试地点或线上会议链接
     */
    @TableField("location")
    private String location;

    /**
     * 面试状态：0-待确认，1-已确认，2-已完成，3-已取消，4-学生缺席，5-企业缺席
     */
    @TableField("status")
    private Integer status;

    /**
     * 面试结果：0-未通过，1-通过，2-待定，空值表示尚未出结果
     */
    @TableField("result")
    private Integer result;

    /**
     * 面试反馈，记录企业对学生表现的评价
     */
    @TableField("feedback")
    private String feedback;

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

    public Long getApplicationId() {
        return applicationId;
    }

    public void setApplicationId(Long applicationId) {
        this.applicationId = applicationId;
    }

    public Long getInterviewerId() {
        return interviewerId;
    }

    public void setInterviewerId(Long interviewerId) {
        this.interviewerId = interviewerId;
    }

    public Integer getInterviewRound() {
        return interviewRound;
    }

    public void setInterviewRound(Integer interviewRound) {
        this.interviewRound = interviewRound;
    }

    public Integer getInterviewType() {
        return interviewType;
    }

    public void setInterviewType(Integer interviewType) {
        this.interviewType = interviewType;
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

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
    }

    public Integer getResult() {
        return result;
    }

    public void setResult(Integer result) {
        this.result = result;
    }

    public String getFeedback() {
        return feedback;
    }

    public void setFeedback(String feedback) {
        this.feedback = feedback;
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
