package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;

/**
 * 招聘岗位表，保存企业发布的校园招聘职位信息
 */
@TableName("job_position")
public class JobPosition {

    /**
     * 招聘岗位主键ID
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 发布岗位的企业ID，关联enterprise_profile.id
     */
    @TableField("enterprise_id")
    private Long enterpriseId;

    /**
     * 岗位发布人ID，关联recruiter_profile.id
     */
    @TableField("recruiter_id")
    private Long recruiterId;

    /**
     * 岗位名称，如Java开发工程师、前端开发实习生
     */
    @TableField("job_name")
    private String jobName;

    /**
     * 岗位类型：1-全职，2-实习，3-兼职，4-校招管培生
     */
    @TableField("job_type")
    private Integer jobType;

    /**
     * 工作城市，如广州、深圳、上海
     */
    @TableField("work_city")
    private String workCity;

    /**
     * 详细工作地点或办公地址
     */
    @TableField("work_address")
    private String workAddress;

    /**
     * 招聘人数
     */
    @TableField("recruit_count")
    private Integer recruitCount;

    /**
     * 最低月薪，单位元
     */
    @TableField("min_salary")
    private BigDecimal minSalary;

    /**
     * 最高月薪，单位元
     */
    @TableField("max_salary")
    private BigDecimal maxSalary;

    /**
     * 学历要求：1-专科及以上，2-本科及以上，3-硕士及以上，4-博士
     */
    @TableField("education_requirement")
    private Integer educationRequirement;

    /**
     * 专业要求，如计算机相关专业，不限专业可填写不限
     */
    @TableField("major_requirement")
    private String majorRequirement;

    /**
     * 岗位职责描述，展示给学生查看
     */
    @TableField("job_description")
    private String jobDescription;

    /**
     * 任职要求描述，展示岗位技能、经验、证书要求
     */
    @TableField("job_requirement")
    private String jobRequirement;

    /**
     * 发布状态：0-草稿，1-待审核，2-已发布，3-审核拒绝，4-已下架
     */
    @TableField("publish_status")
    private Integer publishStatus;

    /**
     * 岗位正式发布时间，状态为已发布时记录
     */
    @TableField("publish_time")
    private LocalDateTime publishTime;

    /**
     * 简历投递截止日期
     */
    @TableField("deadline_date")
    private LocalDate deadlineDate;

    /**
     * 岗位浏览次数，用于热门岗位统计
     */
    @TableField("view_count")
    private Integer viewCount;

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

    public String getJobName() {
        return jobName;
    }

    public void setJobName(String jobName) {
        this.jobName = jobName;
    }

    public Integer getJobType() {
        return jobType;
    }

    public void setJobType(Integer jobType) {
        this.jobType = jobType;
    }

    public String getWorkCity() {
        return workCity;
    }

    public void setWorkCity(String workCity) {
        this.workCity = workCity;
    }

    public String getWorkAddress() {
        return workAddress;
    }

    public void setWorkAddress(String workAddress) {
        this.workAddress = workAddress;
    }

    public Integer getRecruitCount() {
        return recruitCount;
    }

    public void setRecruitCount(Integer recruitCount) {
        this.recruitCount = recruitCount;
    }

    public BigDecimal getMinSalary() {
        return minSalary;
    }

    public void setMinSalary(BigDecimal minSalary) {
        this.minSalary = minSalary;
    }

    public BigDecimal getMaxSalary() {
        return maxSalary;
    }

    public void setMaxSalary(BigDecimal maxSalary) {
        this.maxSalary = maxSalary;
    }

    public Integer getEducationRequirement() {
        return educationRequirement;
    }

    public void setEducationRequirement(Integer educationRequirement) {
        this.educationRequirement = educationRequirement;
    }

    public String getMajorRequirement() {
        return majorRequirement;
    }

    public void setMajorRequirement(String majorRequirement) {
        this.majorRequirement = majorRequirement;
    }

    public String getJobDescription() {
        return jobDescription;
    }

    public void setJobDescription(String jobDescription) {
        this.jobDescription = jobDescription;
    }

    public String getJobRequirement() {
        return jobRequirement;
    }

    public void setJobRequirement(String jobRequirement) {
        this.jobRequirement = jobRequirement;
    }

    public Integer getPublishStatus() {
        return publishStatus;
    }

    public void setPublishStatus(Integer publishStatus) {
        this.publishStatus = publishStatus;
    }

    public LocalDateTime getPublishTime() {
        return publishTime;
    }

    public void setPublishTime(LocalDateTime publishTime) {
        this.publishTime = publishTime;
    }

    public LocalDate getDeadlineDate() {
        return deadlineDate;
    }

    public void setDeadlineDate(LocalDate deadlineDate) {
        this.deadlineDate = deadlineDate;
    }

    public Integer getViewCount() {
        return viewCount;
    }

    public void setViewCount(Integer viewCount) {
        this.viewCount = viewCount;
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
