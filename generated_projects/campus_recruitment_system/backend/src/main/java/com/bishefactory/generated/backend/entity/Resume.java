package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 学生简历表，保存学生在线简历、附件简历和求职意向信息
 */
@TableName("resume")
public class Resume {

    /**
     * 简历主键ID
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 学生档案ID，关联student_profile.id
     */
    @TableField("student_id")
    private Long studentId;

    /**
     * 简历名称，如默认简历、Java后端求职简历
     */
    @TableField("resume_name")
    private String resumeName;

    /**
     * 期望岗位名称
     */
    @TableField("expected_position")
    private String expectedPosition;

    /**
     * 期望工作城市
     */
    @TableField("expected_city")
    private String expectedCity;

    /**
     * 期望月薪，单位元
     */
    @TableField("expected_salary")
    private BigDecimal expectedSalary;

    /**
     * 自我评价，概述学生优势、技能和求职意向
     */
    @TableField("self_evaluation")
    private String selfEvaluation;

    /**
     * 技能特长，如Java、Vue3、MySQL、Spring Boot等
     */
    @TableField("skills")
    private String skills;

    /**
     * 项目经历，记录课程项目、实习项目或毕业设计项目
     */
    @TableField("project_experience")
    private String projectExperience;

    /**
     * 实习经历，记录实习公司、岗位、时间和工作内容
     */
    @TableField("internship_experience")
    private String internshipExperience;

    /**
     * 证书信息，如英语四六级、软考、竞赛获奖等
     */
    @TableField("certificate_info")
    private String certificateInfo;

    /**
     * 附件简历文件地址，支持PDF或Word文件
     */
    @TableField("attachment_url")
    private String attachmentUrl;

    /**
     * 是否默认简历：0-否，1-是
     */
    @TableField("is_default")
    private Integer isDefault;

    /**
     * 简历可见性：0-仅自己可见，1-投递企业可见，2-平台企业可见
     */
    @TableField("visibility")
    private Integer visibility;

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

    public Long getStudentId() {
        return studentId;
    }

    public void setStudentId(Long studentId) {
        this.studentId = studentId;
    }

    public String getResumeName() {
        return resumeName;
    }

    public void setResumeName(String resumeName) {
        this.resumeName = resumeName;
    }

    public String getExpectedPosition() {
        return expectedPosition;
    }

    public void setExpectedPosition(String expectedPosition) {
        this.expectedPosition = expectedPosition;
    }

    public String getExpectedCity() {
        return expectedCity;
    }

    public void setExpectedCity(String expectedCity) {
        this.expectedCity = expectedCity;
    }

    public BigDecimal getExpectedSalary() {
        return expectedSalary;
    }

    public void setExpectedSalary(BigDecimal expectedSalary) {
        this.expectedSalary = expectedSalary;
    }

    public String getSelfEvaluation() {
        return selfEvaluation;
    }

    public void setSelfEvaluation(String selfEvaluation) {
        this.selfEvaluation = selfEvaluation;
    }

    public String getSkills() {
        return skills;
    }

    public void setSkills(String skills) {
        this.skills = skills;
    }

    public String getProjectExperience() {
        return projectExperience;
    }

    public void setProjectExperience(String projectExperience) {
        this.projectExperience = projectExperience;
    }

    public String getInternshipExperience() {
        return internshipExperience;
    }

    public void setInternshipExperience(String internshipExperience) {
        this.internshipExperience = internshipExperience;
    }

    public String getCertificateInfo() {
        return certificateInfo;
    }

    public void setCertificateInfo(String certificateInfo) {
        this.certificateInfo = certificateInfo;
    }

    public String getAttachmentUrl() {
        return attachmentUrl;
    }

    public void setAttachmentUrl(String attachmentUrl) {
        this.attachmentUrl = attachmentUrl;
    }

    public Integer getIsDefault() {
        return isDefault;
    }

    public void setIsDefault(Integer isDefault) {
        this.isDefault = isDefault;
    }

    public Integer getVisibility() {
        return visibility;
    }

    public void setVisibility(Integer visibility) {
        this.visibility = visibility;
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
