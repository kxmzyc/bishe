package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 考试发布表，存储一次考试的时间、试卷、发布人和状态
 */
@TableName("exam")
public class Exam {

    /**
     * 考试主键ID，自增唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 考试名称，例如Java程序设计期末考试
     */
    @TableField("exam_name")
    private String examName;

    /**
     * 考试使用的试卷ID，关联exam_paper.id
     */
    @TableField("paper_id")
    private Long paperId;

    /**
     * 考试所属科目ID，关联subject.id，便于按科目统计
     */
    @TableField("subject_id")
    private Long subjectId;

    /**
     * 发布考试的教师或管理员ID，关联sys_user.id
     */
    @TableField("creator_id")
    private Long creatorId;

    /**
     * 考试开始时间，学生只能在该时间之后进入考试
     */
    @TableField("start_time")
    private LocalDateTime startTime;

    /**
     * 考试结束时间，学生超过该时间不能继续提交
     */
    @TableField("end_time")
    private LocalDateTime endTime;

    /**
     * 考试时长，单位分钟，用于前端倒计时和自动交卷
     */
    @TableField("duration_minutes")
    private Integer durationMinutes;

    /**
     * 允许提交次数，默认1次
     */
    @TableField("allow_submit_times")
    private Integer allowSubmitTimes;

    /**
     * 考试状态：0未发布，1已发布，2已结束
     */
    @TableField("status")
    private Integer status;

    /**
     * 考试备注或注意事项，展示给学生查看
     */
    @TableField("remark")
    private String remark;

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

    public String getExamName() {
        return examName;
    }

    public void setExamName(String examName) {
        this.examName = examName;
    }

    public Long getPaperId() {
        return paperId;
    }

    public void setPaperId(Long paperId) {
        this.paperId = paperId;
    }

    public Long getSubjectId() {
        return subjectId;
    }

    public void setSubjectId(Long subjectId) {
        this.subjectId = subjectId;
    }

    public Long getCreatorId() {
        return creatorId;
    }

    public void setCreatorId(Long creatorId) {
        this.creatorId = creatorId;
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

    public Integer getDurationMinutes() {
        return durationMinutes;
    }

    public void setDurationMinutes(Integer durationMinutes) {
        this.durationMinutes = durationMinutes;
    }

    public Integer getAllowSubmitTimes() {
        return allowSubmitTimes;
    }

    public void setAllowSubmitTimes(Integer allowSubmitTimes) {
        this.allowSubmitTimes = allowSubmitTimes;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
    }

    public String getRemark() {
        return remark;
    }

    public void setRemark(String remark) {
        this.remark = remark;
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
