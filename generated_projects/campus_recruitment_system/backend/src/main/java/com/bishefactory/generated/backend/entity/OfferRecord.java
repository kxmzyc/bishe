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
 * 录用通知表，记录企业向学生发放的Offer及学生确认结果
 */
@TableName("offer_record")
public class OfferRecord {

    /**
     * 录用通知主键ID
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 投递记录ID，关联job_application.id，一个投递通常对应一份最终Offer
     */
    @TableField("application_id")
    private Long applicationId;

    /**
     * Offer编号，系统生成，用于录用通知追踪
     */
    @TableField("offer_no")
    private String offerNo;

    /**
     * 录用月薪金额，单位元，可根据企业策略为空
     */
    @TableField("salary_amount")
    private BigDecimal salaryAmount;

    /**
     * 录用工作城市
     */
    @TableField("work_city")
    private String workCity;

    /**
     * 预计报到日期
     */
    @TableField("report_date")
    private LocalDate reportDate;

    /**
     * 试用期月数，如3或6
     */
    @TableField("probation_months")
    private Integer probationMonths;

    /**
     * 录用通知正文，包含岗位、薪资、报到要求等内容
     */
    @TableField("offer_content")
    private String offerContent;

    /**
     * Offer状态：0-待学生确认，1-学生接受，2-学生拒绝，3-企业撤回，4-已过期
     */
    @TableField("status")
    private Integer status;

    /**
     * 学生响应Offer的时间，接受或拒绝时记录
     */
    @TableField("response_time")
    private LocalDateTime responseTime;

    /**
     * Offer过期时间，超过该时间学生未响应则可标记过期
     */
    @TableField("expire_time")
    private LocalDateTime expireTime;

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

    public String getOfferNo() {
        return offerNo;
    }

    public void setOfferNo(String offerNo) {
        this.offerNo = offerNo;
    }

    public BigDecimal getSalaryAmount() {
        return salaryAmount;
    }

    public void setSalaryAmount(BigDecimal salaryAmount) {
        this.salaryAmount = salaryAmount;
    }

    public String getWorkCity() {
        return workCity;
    }

    public void setWorkCity(String workCity) {
        this.workCity = workCity;
    }

    public LocalDate getReportDate() {
        return reportDate;
    }

    public void setReportDate(LocalDate reportDate) {
        this.reportDate = reportDate;
    }

    public Integer getProbationMonths() {
        return probationMonths;
    }

    public void setProbationMonths(Integer probationMonths) {
        this.probationMonths = probationMonths;
    }

    public String getOfferContent() {
        return offerContent;
    }

    public void setOfferContent(String offerContent) {
        this.offerContent = offerContent;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
    }

    public LocalDateTime getResponseTime() {
        return responseTime;
    }

    public void setResponseTime(LocalDateTime responseTime) {
        this.responseTime = responseTime;
    }

    public LocalDateTime getExpireTime() {
        return expireTime;
    }

    public void setExpireTime(LocalDateTime expireTime) {
        this.expireTime = expireTime;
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
