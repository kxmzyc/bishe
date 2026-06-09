package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 图书预约表，记录读者对暂不可借图书的预约和到书通知状态
 */
@TableName("reservation")
public class Reservation {

    /**
     * 预约记录主键ID，唯一标识一次图书预约业务
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 预约用户ID，关联sys_user.id，表示发起预约的读者
     */
    @TableField("user_id")
    private Long userId;

    /**
     * 预约图书ID，关联book.id，表示预约的书目
     */
    @TableField("book_id")
    private Long bookId;

    /**
     * 预约时间，记录读者提交预约申请的时间
     */
    @TableField("reservation_time")
    private LocalDateTime reservationTime;

    /**
     * 预约过期时间，超过该时间未取书则预约失效
     */
    @TableField("expire_time")
    private LocalDateTime expireTime;

    /**
     * 预约状态：1预约中，2已到书，3已借阅，4已取消，5已过期
     */
    @TableField("status")
    private Integer status;

    /**
     * 通知时间，到书后系统通知读者取书的时间
     */
    @TableField("notify_time")
    private LocalDateTime notifyTime;

    /**
     * 预约备注，记录取消原因或管理员处理说明
     */
    @TableField("remark")
    private String remark;

    /**
     * 创建时间，记录预约记录首次创建时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录预约记录最近一次修改时间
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

    public Long getBookId() {
        return bookId;
    }

    public void setBookId(Long bookId) {
        this.bookId = bookId;
    }

    public LocalDateTime getReservationTime() {
        return reservationTime;
    }

    public void setReservationTime(LocalDateTime reservationTime) {
        this.reservationTime = reservationTime;
    }

    public LocalDateTime getExpireTime() {
        return expireTime;
    }

    public void setExpireTime(LocalDateTime expireTime) {
        this.expireTime = expireTime;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
    }

    public LocalDateTime getNotifyTime() {
        return notifyTime;
    }

    public void setNotifyTime(LocalDateTime notifyTime) {
        this.notifyTime = notifyTime;
    }

    public String getRemark() {
        return remark;
    }

    public void setRemark(String remark) {
        this.remark = remark;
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
