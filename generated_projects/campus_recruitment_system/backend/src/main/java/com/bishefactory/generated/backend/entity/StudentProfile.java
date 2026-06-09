package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 学生档案表，保存学生学籍、专业、毕业年份和就业状态信息
 */
@TableName("student_profile")
public class StudentProfile {

    /**
     * 学生档案主键ID
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 用户ID，关联sys_user.id，一个学生用户对应一份学生档案
     */
    @TableField("user_id")
    private Long userId;

    /**
     * 学号，学校内唯一，用于学生身份识别
     */
    @TableField("student_no")
    private String studentNo;

    /**
     * 所属学院名称，如计算机学院
     */
    @TableField("college")
    private String college;

    /**
     * 专业名称，如软件工程、计算机科学与技术
     */
    @TableField("major")
    private String major;

    /**
     * 入学年份，如2021
     */
    @TableField("grade_year")
    private Integer gradeYear;

    /**
     * 毕业年份，如2025
     */
    @TableField("graduation_year")
    private Integer graduationYear;

    /**
     * 学历层次：1-专科，2-本科，3-硕士，4-博士
     */
    @TableField("education_level")
    private Integer educationLevel;

    /**
     * 平均绩点，范围通常为0.00到5.00
     */
    @TableField("gpa")
    private BigDecimal gpa;

    /**
     * 就业状态：0-未就业，1-求职中，2-已签约，3-升学，4-其他
     */
    @TableField("employment_status")
    private Integer employmentStatus;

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

    public String getStudentNo() {
        return studentNo;
    }

    public void setStudentNo(String studentNo) {
        this.studentNo = studentNo;
    }

    public String getCollege() {
        return college;
    }

    public void setCollege(String college) {
        this.college = college;
    }

    public String getMajor() {
        return major;
    }

    public void setMajor(String major) {
        this.major = major;
    }

    public Integer getGradeYear() {
        return gradeYear;
    }

    public void setGradeYear(Integer gradeYear) {
        this.gradeYear = gradeYear;
    }

    public Integer getGraduationYear() {
        return graduationYear;
    }

    public void setGraduationYear(Integer graduationYear) {
        this.graduationYear = graduationYear;
    }

    public Integer getEducationLevel() {
        return educationLevel;
    }

    public void setEducationLevel(Integer educationLevel) {
        this.educationLevel = educationLevel;
    }

    public BigDecimal getGpa() {
        return gpa;
    }

    public void setGpa(BigDecimal gpa) {
        this.gpa = gpa;
    }

    public Integer getEmploymentStatus() {
        return employmentStatus;
    }

    public void setEmploymentStatus(Integer employmentStatus) {
        this.employmentStatus = employmentStatus;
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
