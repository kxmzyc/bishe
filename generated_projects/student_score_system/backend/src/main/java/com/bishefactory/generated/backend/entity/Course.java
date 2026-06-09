package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 课程表，维护课程基础信息和学分学时信息
 */
@TableName("course")
public class Course {

    /**
     * 主键ID，课程唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 开课院系ID，关联department.id，表示课程归属院系
     */
    @TableField("department_id")
    private Long departmentId;

    /**
     * 课程编码，全校唯一，如CS101
     */
    @TableField("course_code")
    private String courseCode;

    /**
     * 课程名称，如数据结构、数据库原理
     */
    @TableField("course_name")
    private String courseName;

    /**
     * 课程类型：1-必修，2-选修，3-公共课，4-实践课
     */
    @TableField("course_type")
    private Integer courseType;

    /**
     * 课程学分，如2.0、3.5，用于绩点计算
     */
    @TableField("credit")
    private BigDecimal credit;

    /**
     * 总学时，表示课程教学总课时
     */
    @TableField("total_hours")
    private Integer totalHours;

    /**
     * 考核方式：1-考试，2-考查，3-论文，4-项目
     */
    @TableField("exam_type")
    private Integer examType;

    /**
     * 课程状态：0-停用，1-启用
     */
    @TableField("status")
    private Integer status;

    /**
     * 创建时间，记录课程数据创建时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录课程数据最后修改时间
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

    public Long getDepartmentId() {
        return departmentId;
    }

    public void setDepartmentId(Long departmentId) {
        this.departmentId = departmentId;
    }

    public String getCourseCode() {
        return courseCode;
    }

    public void setCourseCode(String courseCode) {
        this.courseCode = courseCode;
    }

    public String getCourseName() {
        return courseName;
    }

    public void setCourseName(String courseName) {
        this.courseName = courseName;
    }

    public Integer getCourseType() {
        return courseType;
    }

    public void setCourseType(Integer courseType) {
        this.courseType = courseType;
    }

    public BigDecimal getCredit() {
        return credit;
    }

    public void setCredit(BigDecimal credit) {
        this.credit = credit;
    }

    public Integer getTotalHours() {
        return totalHours;
    }

    public void setTotalHours(Integer totalHours) {
        this.totalHours = totalHours;
    }

    public Integer getExamType() {
        return examType;
    }

    public void setExamType(Integer examType) {
        this.examType = examType;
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
