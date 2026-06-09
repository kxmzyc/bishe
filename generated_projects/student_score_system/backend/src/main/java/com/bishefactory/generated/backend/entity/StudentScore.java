package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 学生成绩表，记录学生在具体教学任务中的成绩明细、审核状态和绩点信息
 */
@TableName("student_score")
public class StudentScore {

    /**
     * 主键ID，学生成绩记录唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 教学任务ID，关联teaching_task.id，表示成绩所属课程教学任务
     */
    @TableField("teaching_task_id")
    private Long teachingTaskId;

    /**
     * 学生ID，关联student.id，表示成绩所属学生
     */
    @TableField("student_id")
    private Long studentId;

    /**
     * 平时成绩，允许为空，录入后参与总评计算
     */
    @TableField("usual_score")
    private BigDecimal usualScore;

    /**
     * 期末或考试成绩，允许为空，录入后参与总评计算
     */
    @TableField("exam_score")
    private BigDecimal examScore;

    /**
     * 总评成绩，可由平时成绩和考试成绩按比例计算得到
     */
    @TableField("total_score")
    private BigDecimal totalScore;

    /**
     * 绩点，如4.00、3.50，用于学业评价
     */
    @TableField("grade_point")
    private BigDecimal gradePoint;

    /**
     * 是否通过：0-未通过，1-通过；总评成绩为空时可为空
     */
    @TableField("pass_flag")
    private Integer passFlag;

    /**
     * 成绩状态：0-未录入，1-已保存，2-已提交，3-已审核
     */
    @TableField("score_status")
    private Integer scoreStatus;

    /**
     * 提交时间，教师提交成绩时记录
     */
    @TableField("submit_time")
    private LocalDateTime submitTime;

    /**
     * 审核时间，管理员或教务审核成绩时记录
     */
    @TableField("audit_time")
    private LocalDateTime auditTime;

    /**
     * 审核用户ID，关联sys_user.id，记录执行审核的用户
     */
    @TableField("audit_user_id")
    private Long auditUserId;

    /**
     * 成绩备注，如缓考、缺考、作弊、补考说明
     */
    @TableField("remark")
    private String remark;

    /**
     * 创建时间，记录成绩数据创建时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录成绩数据最后修改时间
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

    public Long getTeachingTaskId() {
        return teachingTaskId;
    }

    public void setTeachingTaskId(Long teachingTaskId) {
        this.teachingTaskId = teachingTaskId;
    }

    public Long getStudentId() {
        return studentId;
    }

    public void setStudentId(Long studentId) {
        this.studentId = studentId;
    }

    public BigDecimal getUsualScore() {
        return usualScore;
    }

    public void setUsualScore(BigDecimal usualScore) {
        this.usualScore = usualScore;
    }

    public BigDecimal getExamScore() {
        return examScore;
    }

    public void setExamScore(BigDecimal examScore) {
        this.examScore = examScore;
    }

    public BigDecimal getTotalScore() {
        return totalScore;
    }

    public void setTotalScore(BigDecimal totalScore) {
        this.totalScore = totalScore;
    }

    public BigDecimal getGradePoint() {
        return gradePoint;
    }

    public void setGradePoint(BigDecimal gradePoint) {
        this.gradePoint = gradePoint;
    }

    public Integer getPassFlag() {
        return passFlag;
    }

    public void setPassFlag(Integer passFlag) {
        this.passFlag = passFlag;
    }

    public Integer getScoreStatus() {
        return scoreStatus;
    }

    public void setScoreStatus(Integer scoreStatus) {
        this.scoreStatus = scoreStatus;
    }

    public LocalDateTime getSubmitTime() {
        return submitTime;
    }

    public void setSubmitTime(LocalDateTime submitTime) {
        this.submitTime = submitTime;
    }

    public LocalDateTime getAuditTime() {
        return auditTime;
    }

    public void setAuditTime(LocalDateTime auditTime) {
        this.auditTime = auditTime;
    }

    public Long getAuditUserId() {
        return auditUserId;
    }

    public void setAuditUserId(Long auditUserId) {
        this.auditUserId = auditUserId;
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
