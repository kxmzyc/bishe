package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 消息通知表，记录系统向学生、企业和教师发送的业务提醒
 */
@TableName("notification_message")
public class NotificationMessage {

    /**
     * 消息通知主键ID
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 接收人用户ID，关联sys_user.id
     */
    @TableField("receiver_user_id")
    private Long receiverUserId;

    /**
     * 发送人用户ID，关联sys_user.id，系统自动发送时可为空
     */
    @TableField("sender_user_id")
    private Long senderUserId;

    /**
     * 消息类型：1-系统通知，2-投递进度，3-面试通知，4-Offer通知，5-招聘会通知
     */
    @TableField("message_type")
    private Integer messageType;

    /**
     * 消息标题，用于通知列表展示
     */
    @TableField("title")
    private String title;

    /**
     * 消息正文，记录通知的详细内容
     */
    @TableField("content")
    private String content;

    /**
     * 关联业务类型，如JOB_APPLICATION、INTERVIEW、OFFER、JOB_FAIR
     */
    @TableField("related_type")
    private String relatedType;

    /**
     * 关联业务数据ID，根据related_type指向对应业务表主键
     */
    @TableField("related_id")
    private Long relatedId;

    /**
     * 阅读状态：0-未读，1-已读
     */
    @TableField("read_status")
    private Integer readStatus;

    /**
     * 阅读时间，用户查看消息时记录
     */
    @TableField("read_time")
    private LocalDateTime readTime;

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

    public Long getReceiverUserId() {
        return receiverUserId;
    }

    public void setReceiverUserId(Long receiverUserId) {
        this.receiverUserId = receiverUserId;
    }

    public Long getSenderUserId() {
        return senderUserId;
    }

    public void setSenderUserId(Long senderUserId) {
        this.senderUserId = senderUserId;
    }

    public Integer getMessageType() {
        return messageType;
    }

    public void setMessageType(Integer messageType) {
        this.messageType = messageType;
    }

    public String getTitle() {
        return title;
    }

    public void setTitle(String title) {
        this.title = title;
    }

    public String getContent() {
        return content;
    }

    public void setContent(String content) {
        this.content = content;
    }

    public String getRelatedType() {
        return relatedType;
    }

    public void setRelatedType(String relatedType) {
        this.relatedType = relatedType;
    }

    public Long getRelatedId() {
        return relatedId;
    }

    public void setRelatedId(Long relatedId) {
        this.relatedId = relatedId;
    }

    public Integer getReadStatus() {
        return readStatus;
    }

    public void setReadStatus(Integer readStatus) {
        this.readStatus = readStatus;
    }

    public LocalDateTime getReadTime() {
        return readTime;
    }

    public void setReadTime(LocalDateTime readTime) {
        this.readTime = readTime;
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
