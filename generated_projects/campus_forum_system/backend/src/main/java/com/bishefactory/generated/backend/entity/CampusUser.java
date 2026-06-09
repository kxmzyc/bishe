package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 校园论坛用户表，存储学生、教师和管理员账号信息
 */
@TableName("campus_user")
public class CampusUser {

    /**
     * 用户主键ID，系统内部唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 登录用户名，要求全系统唯一，支持学号或自定义账号
     */
    @TableField("username")
    private String username;

    /**
     * 用户密码加密后的哈希值，不存储明文密码
     */
    @TableField("password_hash")
    private String passwordHash;

    /**
     * 用户昵称，用于论坛页面展示
     */
    @TableField("nickname")
    private String nickname;

    /**
     * 用户头像图片访问地址，可为空
     */
    @TableField("avatar_url")
    private String avatarUrl;

    /**
     * 用户邮箱，用于账号绑定、通知和找回密码
     */
    @TableField("email")
    private String email;

    /**
     * 用户手机号，用于账号绑定或安全验证
     */
    @TableField("mobile")
    private String mobile;

    /**
     * 学生学号或教职工工号，用于校园身份识别
     */
    @TableField("student_no")
    private String studentNo;

    /**
     * 真实姓名，用于后台审核和校园身份核验
     */
    @TableField("real_name")
    private String realName;

    /**
     * 性别：0未知，1男，2女
     */
    @TableField("gender")
    private Integer gender;

    /**
     * 用户类型：1学生，2教师，3管理员
     */
    @TableField("user_type")
    private Integer userType;

    /**
     * 账号状态：0禁用，1正常，2待审核
     */
    @TableField("status")
    private Integer status;

    /**
     * 个人简介，用于展示用户的个性签名或自我介绍
     */
    @TableField("bio")
    private String bio;

    /**
     * 最近一次登录时间，用于安全审计和活跃度统计
     */
    @TableField("last_login_time")
    private LocalDateTime lastLoginTime;

    /**
     * 最近一次登录IP地址，兼容IPv4和IPv6
     */
    @TableField("last_login_ip")
    private String lastLoginIp;

    /**
     * 创建时间，记录数据首次写入时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录数据最近一次修改时间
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

    public String getPasswordHash() {
        return passwordHash;
    }

    public void setPasswordHash(String passwordHash) {
        this.passwordHash = passwordHash;
    }

    public String getNickname() {
        return nickname;
    }

    public void setNickname(String nickname) {
        this.nickname = nickname;
    }

    public String getAvatarUrl() {
        return avatarUrl;
    }

    public void setAvatarUrl(String avatarUrl) {
        this.avatarUrl = avatarUrl;
    }

    public String getEmail() {
        return email;
    }

    public void setEmail(String email) {
        this.email = email;
    }

    public String getMobile() {
        return mobile;
    }

    public void setMobile(String mobile) {
        this.mobile = mobile;
    }

    public String getStudentNo() {
        return studentNo;
    }

    public void setStudentNo(String studentNo) {
        this.studentNo = studentNo;
    }

    public String getRealName() {
        return realName;
    }

    public void setRealName(String realName) {
        this.realName = realName;
    }

    public Integer getGender() {
        return gender;
    }

    public void setGender(Integer gender) {
        this.gender = gender;
    }

    public Integer getUserType() {
        return userType;
    }

    public void setUserType(Integer userType) {
        this.userType = userType;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
    }

    public String getBio() {
        return bio;
    }

    public void setBio(String bio) {
        this.bio = bio;
    }

    public LocalDateTime getLastLoginTime() {
        return lastLoginTime;
    }

    public void setLastLoginTime(LocalDateTime lastLoginTime) {
        this.lastLoginTime = lastLoginTime;
    }

    public String getLastLoginIp() {
        return lastLoginIp;
    }

    public void setLastLoginIp(String lastLoginIp) {
        this.lastLoginIp = lastLoginIp;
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
