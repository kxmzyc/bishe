package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 岗位投递表，记录学生对招聘岗位的简历投递及处理进度
 */
@TableName("job_application")
public class JobApplication {

    /**
     * 岗位投递主键ID
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 岗位ID，关联job_position.id
     */
    @TableField("job_id")
    private Long jobId;

    /**
     * 投递学生档案ID，关联student_profile.id
     */
    @TableField("student_id")
    private Long studentId;

    /**
     * 投递使用的简历ID，关联resume.id
     */
    @TableField("resume_id")
    private Long resumeId;

    /**
     * 投递编号，系统生成，用于学生和企业查询投递记录
     */
    @TableField("application_no")
    private String applicationNo;

    /**
     * 投递时间
     */
    @TableField("apply_time")
    private LocalDateTime applyTime;

    /**
     * 投递状态：0-已投递，1-企业已查看，2-进入面试，3-不合适，4-已录用，5-学生撤回
     */
    @TableField("status")
    private Integer status;

    /**
     * 企业处理备注，如不合适原因或面试说明
     */
    @TableField("enterprise_remark")
    private String enterpriseRemark;

    /**
     * 学生投递备注，如补充说明或撤回原因
     */
    @TableField("student_remark")
    private String studentRemark;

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

    public Long getJobId() {
        return jobId;
    }

    public void setJobId(Long jobId) {
        this.jobId = jobId;
    }

    public Long getStudentId() {
        return studentId;
    }

    public void setStudentId(Long studentId) {
        this.studentId = studentId;
    }

    public Long getResumeId() {
        return resumeId;
    }

    public void setResumeId(Long resumeId) {
        this.resumeId = resumeId;
    }

    public String getApplicationNo() {
        return applicationNo;
    }

    public void setApplicationNo(String applicationNo) {
        this.applicationNo = applicationNo;
    }

    public LocalDateTime getApplyTime() {
        return applyTime;
    }

    public void setApplyTime(LocalDateTime applyTime) {
        this.applyTime = applyTime;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
    }

    public String getEnterpriseRemark() {
        return enterpriseRemark;
    }

    public void setEnterpriseRemark(String enterpriseRemark) {
        this.enterpriseRemark = enterpriseRemark;
    }

    public String getStudentRemark() {
        return studentRemark;
    }

    public void setStudentRemark(String studentRemark) {
        this.studentRemark = studentRemark;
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
