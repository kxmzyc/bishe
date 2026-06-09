package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 教学任务表，维护课程、教师、班级、学年学期之间的授课关系
 */
@TableName("teaching_task")
public class TeachingTask {

    /**
     * 主键ID，教学任务唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 课程ID，关联course.id，表示本次教学任务对应课程
     */
    @TableField("course_id")
    private Long courseId;

    /**
     * 任课教师ID，关联teacher.id，表示负责授课教师
     */
    @TableField("teacher_id")
    private Long teacherId;

    /**
     * 授课班级ID，关联class_info.id，表示本次授课面向的班级
     */
    @TableField("class_id")
    private Long classId;

    /**
     * 学年，如2024-2025，用于区分教学年度
     */
    @TableField("academic_year")
    private String academicYear;

    /**
     * 学期：1-第一学期，2-第二学期，3-小学期
     */
    @TableField("semester")
    private Integer semester;

    /**
     * 课程满分，默认100分，用于成绩校验
     */
    @TableField("max_score")
    private BigDecimal maxScore;

    /**
     * 平时成绩占比百分数，如30.00表示30%
     */
    @TableField("usual_score_ratio")
    private BigDecimal usualScoreRatio;

    /**
     * 考试成绩占比百分数，如70.00表示70%
     */
    @TableField("exam_score_ratio")
    private BigDecimal examScoreRatio;

    /**
     * 教学任务状态：0-未开始，1-进行中，2-已结课，3-已归档
     */
    @TableField("task_status")
    private Integer taskStatus;

    /**
     * 创建时间，记录教学任务创建时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录教学任务最后修改时间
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

    public Long getCourseId() {
        return courseId;
    }

    public void setCourseId(Long courseId) {
        this.courseId = courseId;
    }

    public Long getTeacherId() {
        return teacherId;
    }

    public void setTeacherId(Long teacherId) {
        this.teacherId = teacherId;
    }

    public Long getClassId() {
        return classId;
    }

    public void setClassId(Long classId) {
        this.classId = classId;
    }

    public String getAcademicYear() {
        return academicYear;
    }

    public void setAcademicYear(String academicYear) {
        this.academicYear = academicYear;
    }

    public Integer getSemester() {
        return semester;
    }

    public void setSemester(Integer semester) {
        this.semester = semester;
    }

    public BigDecimal getMaxScore() {
        return maxScore;
    }

    public void setMaxScore(BigDecimal maxScore) {
        this.maxScore = maxScore;
    }

    public BigDecimal getUsualScoreRatio() {
        return usualScoreRatio;
    }

    public void setUsualScoreRatio(BigDecimal usualScoreRatio) {
        this.usualScoreRatio = usualScoreRatio;
    }

    public BigDecimal getExamScoreRatio() {
        return examScoreRatio;
    }

    public void setExamScoreRatio(BigDecimal examScoreRatio) {
        this.examScoreRatio = examScoreRatio;
    }

    public Integer getTaskStatus() {
        return taskStatus;
    }

    public void setTaskStatus(Integer taskStatus) {
        this.taskStatus = taskStatus;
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
