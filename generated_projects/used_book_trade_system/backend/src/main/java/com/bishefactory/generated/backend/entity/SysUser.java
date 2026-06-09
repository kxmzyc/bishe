package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 系统用户表，存储买家、卖家和管理员的基础账号信息
 */
@TableName("sys_user")
public class SysUser {

    /**
     * 用户主键ID，系统自动生成，唯一标识一个用户
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 登录用户名，系统内唯一，用于账号密码登录
     */
    @TableField("username")
    private String username;

    /**
     * 登录密码密文，存储BCrypt等加密后的密码，不保存明文
     */
    @TableField("password")
    private String password;

    /**
     * 用户昵称，用于页面展示和交易沟通
     */
    @TableField("nickname")
    private String nickname;

    /**
     * 用户手机号，可用于登录、联系买卖双方和接收通知
     */
    @TableField("phone")
    private String phone;

    /**
     * 用户邮箱，可用于找回密码和接收系统通知
     */
    @TableField("email")
    private String email;

    /**
     * 用户头像图片访问地址，存储相对路径或完整URL
     */
    @TableField("avatar_url")
    private String avatarUrl;

    /**
     * 用户性别：0未知，1男，2女
     */
    @TableField("gender")
    private Integer gender;

    /**
     * 用户角色：1普通用户，2管理员
     */
    @TableField("role")
    private Integer role;

    /**
     * 账号状态：0禁用，1正常
     */
    @TableField("status")
    private Integer status;

    /**
     * 最近一次登录时间，用于安全审计和活跃度统计
     */
    @TableField("last_login_time")
    private LocalDateTime lastLoginTime;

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
     * 逻辑删除标记：0未删除，1已删除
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

    public Integer getRole() {
        return role;
    }

    public void setRole(Integer role) {
        this.role = role;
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
