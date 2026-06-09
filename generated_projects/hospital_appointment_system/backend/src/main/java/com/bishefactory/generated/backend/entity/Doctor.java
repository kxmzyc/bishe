package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 医生信息表，存储医生所属科室、职称、挂号费和出诊状态
 */
@TableName("doctor")
public class Doctor {

    /**
     * 医生主键ID
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 关联系统用户ID，一个医生对应一个登录账号
     */
    @TableField("user_id")
    private Long userId;

    /**
     * 所属科室ID
     */
    @TableField("department_id")
    private Long departmentId;

    /**
     * 医生工号，全系统唯一
     */
    @TableField("doctor_no")
    private String doctorNo;

    /**
     * 医生姓名
     */
    @TableField("name")
    private String name;

    /**
     * 医生性别：0未知，1男，2女
     */
    @TableField("gender")
    private Integer gender;

    /**
     * 医生职称，如主任医师、副主任医师、主治医师
     */
    @TableField("title")
    private String title;

    /**
     * 医生擅长方向，如高血压、糖尿病、呼吸系统疾病
     */
    @TableField("specialty")
    private String specialty;

    /**
     * 医生个人简介，用于患者预约时查看
     */
    @TableField("introduction")
    private String introduction;

    /**
     * 挂号咨询费用，单位元
     */
    @TableField("consultation_fee")
    private BigDecimal consultationFee;

    /**
     * 从业年限
     */
    @TableField("working_years")
    private Integer workingYears;

    /**
     * 医生状态：0停诊，1正常出诊
     */
    @TableField("status")
    private Integer status;

    /**
     * 记录创建时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 记录最后更新时间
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

    public Long getUserId() {
        return userId;
    }

    public void setUserId(Long userId) {
        this.userId = userId;
    }

    public Long getDepartmentId() {
        return departmentId;
    }

    public void setDepartmentId(Long departmentId) {
        this.departmentId = departmentId;
    }

    public String getDoctorNo() {
        return doctorNo;
    }

    public void setDoctorNo(String doctorNo) {
        this.doctorNo = doctorNo;
    }

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    public Integer getGender() {
        return gender;
    }

    public void setGender(Integer gender) {
        this.gender = gender;
    }

    public String getTitle() {
        return title;
    }

    public void setTitle(String title) {
        this.title = title;
    }

    public String getSpecialty() {
        return specialty;
    }

    public void setSpecialty(String specialty) {
        this.specialty = specialty;
    }

    public String getIntroduction() {
        return introduction;
    }

    public void setIntroduction(String introduction) {
        this.introduction = introduction;
    }

    public BigDecimal getConsultationFee() {
        return consultationFee;
    }

    public void setConsultationFee(BigDecimal consultationFee) {
        this.consultationFee = consultationFee;
    }

    public Integer getWorkingYears() {
        return workingYears;
    }

    public void setWorkingYears(Integer workingYears) {
        this.workingYears = workingYears;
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
