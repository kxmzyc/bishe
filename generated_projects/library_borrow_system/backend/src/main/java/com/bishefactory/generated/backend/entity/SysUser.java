package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 系统用户表，存储读者和管理员的基础账号信息
 */
@TableName("sys_user")
public class SysUser {

    /**
     * 用户主键ID，系统内唯一标识一个登录账号
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 登录用户名，用于系统登录，要求全库唯一
     */
    @TableField("username")
    private String username;

    /**
     * 登录密码密文，建议后端使用BCrypt等算法加密后存储
     */
    @TableField("password")
    private String password;

    /**
     * 真实姓名，用于借阅登记、后台管理和页面展示
     */
    @TableField("real_name")
    private String realName;

    /**
     * 学号或工号，读者为学号，管理员或教师可为空
     */
    @TableField("student_no")
    private String studentNo;

    /**
     * 手机号码，用于联系读者和逾期提醒
     */
    @TableField("phone")
    private String phone;

    /**
     * 电子邮箱，用于接收系统通知，可为空
     */
    @TableField("email")
    private String email;

    /**
     * 性别：0未知，1男，2女
     */
    @TableField("gender")
    private Integer gender;

    /**
     * 用户类型：1读者，2管理员
     */
    @TableField("user_type")
    private Integer userType;

    /**
     * 账号状态：0禁用，1正常
     */
    @TableField("status")
    private Integer status;

    /**
     * 最大可借图书数量，用于限制读者同时借阅册数
     */
    @TableField("max_borrow_count")
    private Integer maxBorrowCount;

    /**
     * 创建时间，记录该用户账号首次写入数据库的时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录该用户账号最近一次被修改的时间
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

    public String getStudentNo() {
        return studentNo;
    }

    public void setStudentNo(String studentNo) {
        this.studentNo = studentNo;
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

    public Integer getMaxBorrowCount() {
        return maxBorrowCount;
    }

    public void setMaxBorrowCount(Integer maxBorrowCount) {
        this.maxBorrowCount = maxBorrowCount;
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
