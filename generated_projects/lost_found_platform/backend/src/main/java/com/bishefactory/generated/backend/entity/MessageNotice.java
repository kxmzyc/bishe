package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 消息通知表，存储系统提醒、认领申请和评论回复等站内消息
 */
@TableName("message_notice")
public class MessageNotice {

    /**
     * 消息通知主键ID，系统内部唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 消息接收用户ID
     */
    @TableField("receiver_id")
    private Long receiverId;

    /**
     * 消息发送用户ID，系统消息可为空
     */
    @TableField("sender_id")
    private Long senderId;

    /**
     * 通知类型：1系统公告，2认领申请，3审核结果，4评论回复，5平台提醒
     */
    @TableField("notice_type")
    private Integer noticeType;

    /**
     * 通知标题，用于消息列表展示
     */
    @TableField("title")
    private String title;

    /**
     * 通知内容摘要或正文
     */
    @TableField("content")
    private String content;

    /**
     * 关联业务类型：1失物信息，2拾物信息，3认领申请，4评论
     */
    @TableField("related_type")
    private Integer relatedType;

    /**
     * 关联业务记录ID，与related_type配合使用
     */
    @TableField("related_id")
    private Long relatedId;

    /**
     * 阅读状态：0未读，1已读
     */
    @TableField("read_status")
    private Integer readStatus;

    /**
     * 用户阅读消息的时间
     */
    @TableField("read_time")
    private LocalDateTime readTime;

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

    public Long getReceiverId() {
        return receiverId;
    }

    public void setReceiverId(Long receiverId) {
        this.receiverId = receiverId;
    }

    public Long getSenderId() {
        return senderId;
    }

    public void setSenderId(Long senderId) {
        this.senderId = senderId;
    }

    public Integer getNoticeType() {
        return noticeType;
    }

    public void setNoticeType(Integer noticeType) {
        this.noticeType = noticeType;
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

    public Integer getRelatedType() {
        return relatedType;
    }

    public void setRelatedType(Integer relatedType) {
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
