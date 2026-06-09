package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 系统用户表，存储管理员、宿管、学生等登录账号信息
 */
@TableName("sys_user")
public class SysUser {

    /**
     * 主键ID，系统用户唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 登录账号，系统内唯一，用于管理员、宿管、学生登录
     */
    @TableField("username")
    private String username;

    /**
     * 登录密码，存储BCrypt等加密后的密码摘要，禁止存储明文
     */
    @TableField("password")
    private String password;

    /**
     * 用户真实姓名，用于页面展示和业务审计
     */
    @TableField("real_name")
    private String realName;

    /**
     * 手机号码，用于联系用户和找回账号
     */
    @TableField("phone")
    private String phone;

    /**
     * 邮箱地址，用于通知或账号扩展功能
     */
    @TableField("email")
    private String email;

    /**
     * 用户类型：1管理员，2宿管，3学生
     */
    @TableField("user_type")
    private Integer userType;

    /**
     * 关联学生ID，当用户类型为学生时关联student表主键
     */
    @TableField("related_student_id")
    private Long relatedStudentId;

    /**
     * 账号状态：0禁用，1启用
     */
    @TableField("status")
    private Integer status;

    /**
     * 最近一次登录时间，用于安全审计
     */
    @TableField("last_login_time")
    private LocalDateTime lastLoginTime;

    /**
     * 创建时间，记录数据首次入库时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录数据最后一次修改时间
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

    public String getUsername() {
        return username;
    }

    public void setUsername(String username) {
        this.username = username;
    }

    public String getPassword() {
        return password;
    }

    public void setPassword(String password) {
        this.password = password;
    }

    public String getRealName() {
        return realName;
    }

    public void setRealName(String realName) {
        this.realName = realName;
    }

    public String getPhone() {
        return phone;
    }

    public void setPhone(String phone) {
        this.phone = phone;
    }

    public String getEmail() {
        return email;
    }

    public void setEmail(String email) {
        this.email = email;
    }

    public Integer getUserType() {
        return userType;
    }

    public void setUserType(Integer userType) {
        this.userType = userType;
    }

    public Long getRelatedStudentId() {
        return relatedStudentId;
    }

    public void setRelatedStudentId(Long relatedStudentId) {
        this.relatedStudentId = relatedStudentId;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
    }

    public LocalDateTime getLastLoginTime() {
        return lastLoginTime;
    }

    public void setLastLoginTime(LocalDateTime lastLoginTime) {
        this.lastLoginTime = lastLoginTime;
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
