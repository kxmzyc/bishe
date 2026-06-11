package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 学生考试记录表，存储学生一次考试的开始、提交、得分和状态
 */
@TableName("exam_record")
public class ExamRecord {

    /**
     * 考试记录主键ID，自增唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 考试ID，关联exam.id
     */
    @TableField("exam_id")
    private Long examId;

    /**
     * 学生用户ID，关联sys_user.id
     */
    @TableField("student_id")
    private Long studentId;

    /**
     * 试卷ID，关联exam_paper.id，记录学生作答时使用的试卷
     */
    @TableField("paper_id")
    private Long paperId;

    /**
     * 学生实际开始考试时间
     */
    @TableField("start_time")
    private LocalDateTime startTime;

    /**
     * 学生实际提交试卷时间，未提交时为空
     */
    @TableField("submit_time")
    private LocalDateTime submitTime;

    /**
     * 实际用时，单位秒，用于统计答题效率
     */
    @TableField("used_seconds")
    private Integer usedSeconds;

    /**
     * 客观题得分，系统自动判分结果
     */
    @TableField("objective_score")
    private BigDecimal objectiveScore;

    /**
     * 主观题得分，教师批阅结果
     */
    @TableField("subjective_score")
    private BigDecimal subjectiveScore;

    /**
     * 最终总分，等于客观题得分加主观题得分
     */
    @TableField("total_score")
    private BigDecimal totalScore;

    /**
     * 是否通过：0未通过，1通过，根据及格分计算
     */
    @TableField("is_passed")
    private Integer isPassed;

    /**
     * 记录状态：0考试中，1已提交待批阅，2已完成批阅，3已作废
     */
    @TableField("record_status")
    private Integer recordStatus;

    /**
     * 考试客户端IP地址，用于异常行为追踪
     */
    @TableField("client_ip")
    private String clientIp;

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

    public Long getExamId() {
        return examId;
    }

    public void setExamId(Long examId) {
        this.examId = examId;
    }

    public Long getStudentId() {
        return studentId;
    }

    public void setStudentId(Long studentId) {
        this.studentId = studentId;
    }

    public Long getPaperId() {
        return paperId;
    }

    public void setPaperId(Long paperId) {
        this.paperId = paperId;
    }

    public LocalDateTime getStartTime() {
        return startTime;
    }

    public void setStartTime(LocalDateTime startTime) {
        this.startTime = startTime;
    }

    public LocalDateTime getSubmitTime() {
        return submitTime;
    }

    public void setSubmitTime(LocalDateTime submitTime) {
        this.submitTime = submitTime;
    }

    public Integer getUsedSeconds() {
        return usedSeconds;
    }

    public void setUsedSeconds(Integer usedSeconds) {
        this.usedSeconds = usedSeconds;
    }

    public BigDecimal getObjectiveScore() {
        return objectiveScore;
    }

    public void setObjectiveScore(BigDecimal objectiveScore) {
        this.objectiveScore = objectiveScore;
    }

    public BigDecimal getSubjectiveScore() {
        return subjectiveScore;
    }

    public void setSubjectiveScore(BigDecimal subjectiveScore) {
        this.subjectiveScore = subjectiveScore;
    }

    public BigDecimal getTotalScore() {
        return totalScore;
    }

    public void setTotalScore(BigDecimal totalScore) {
        this.totalScore = totalScore;
    }

    public Integer getIsPassed() {
        return isPassed;
    }

    public void setIsPassed(Integer isPassed) {
        this.isPassed = isPassed;
    }

    public Integer getRecordStatus() {
        return recordStatus;
    }

    public void setRecordStatus(Integer recordStatus) {
        this.recordStatus = recordStatus;
    }

    public String getClientIp() {
        return clientIp;
    }

    public void setClientIp(String clientIp) {
        this.clientIp = clientIp;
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
