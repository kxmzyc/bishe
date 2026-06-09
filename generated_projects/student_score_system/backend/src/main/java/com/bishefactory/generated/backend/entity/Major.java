package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 专业表，维护院系下属专业信息
 */
@TableName("major")
public class Major {

    /**
     * 主键ID，专业唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 院系ID，关联department.id，表示专业所属院系
     */
    @TableField("department_id")
    private Long departmentId;

    /**
     * 专业编码，如080901，用于专业唯一识别
     */
    @TableField("major_code")
    private String majorCode;

    /**
     * 专业名称，如计算机科学与技术
     */
    @TableField("major_name")
    private String majorName;

    /**
     * 标准学制年限，通常为3、4或5年
     */
    @TableField("education_years")
    private Integer educationYears;

    /**
     * 授予学位类型，如工学学士、理学学士
     */
    @TableField("degree_type")
    private String degreeType;

    /**
     * 专业状态：0-停用，1-启用
     */
    @TableField("status")
    private Integer status;

    /**
     * 创建时间，记录专业数据创建时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录专业数据最后修改时间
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

    public String getMajorCode() {
        return majorCode;
    }

    public void setMajorCode(String majorCode) {
        this.majorCode = majorCode;
    }

    public String getMajorName() {
        return majorName;
    }

    public void setMajorName(String majorName) {
        this.majorName = majorName;
    }

    public Integer getEducationYears() {
        return educationYears;
    }

    public void setEducationYears(Integer educationYears) {
        this.educationYears = educationYears;
    }

    public String getDegreeType() {
        return degreeType;
    }

    public void setDegreeType(String degreeType) {
        this.degreeType = degreeType;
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
