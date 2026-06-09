package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 系统用户表，统一存储顾客、商家管理员、配送员和系统管理员账号信息
 */
@TableName("sys_user")
public class SysUser {

    /**
     * 用户主键ID，系统内所有用户的唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 登录用户名，要求全局唯一，用于后台或前台登录
     */
    @TableField("username")
    private String username;

    /**
     * 用户密码加密后的哈希值，禁止存储明文密码
     */
    @TableField("password_hash")
    private String passwordHash;

    /**
     * 用户真实姓名或管理员姓名，用于订单联系人或后台展示
     */
    @TableField("real_name")
    private String realName;

    /**
     * 用户昵称，用于前端个人中心展示
     */
    @TableField("nickname")
    private String nickname;

    /**
     * 手机号，要求全局唯一，用于登录、下单联系和配送联系
     */
    @TableField("phone")
    private String phone;

    /**
     * 电子邮箱，用于找回密码或接收系统通知
     */
    @TableField("email")
    private String email;

    /**
     * 头像图片访问地址，存储相对路径或完整URL
     */
    @TableField("avatar_url")
    private String avatarUrl;

    /**
     * 性别：0未知，1男，2女
     */
    @TableField("gender")
    private Integer gender;

    /**
     * 用户角色：1普通顾客，2商家管理员，3配送员，9系统管理员
     */
    @TableField("user_role")
    private Integer userRole;

    /**
     * 账号状态：0禁用，1正常
     */
    @TableField("user_status")
    private Integer userStatus;

    /**
     * 最近一次登录时间，用于安全审计和用户活跃度统计
     */
    @TableField("last_login_time")
    private LocalDateTime lastLoginTime;

    /**
     * 创建时间，记录数据首次写入时间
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

    public String getPasswordHash() {
        return passwordHash;
    }

    public void setPasswordHash(String passwordHash) {
        this.passwordHash = passwordHash;
    }

    public String getRealName() {
        return realName;
    }

    public void setRealName(String realName) {
        this.realName = realName;
    }

    public String getNickname() {
        return nickname;
    }

    public void setNickname(String nickname) {
        this.nickname = nickname;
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

    public String getAvatarUrl() {
        return avatarUrl;
    }

    public void setAvatarUrl(String avatarUrl) {
        this.avatarUrl = avatarUrl;
    }

    public Integer getGender() {
        return gender;
    }

    public void setGender(Integer gender) {
        this.gender = gender;
    }

    public Integer getUserRole() {
        return userRole;
    }

    public void setUserRole(Integer userRole) {
        this.userRole = userRole;
    }

    public Integer getUserStatus() {
        return userStatus;
    }

    public void setUserStatus(Integer userStatus) {
        this.userStatus = userStatus;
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
