package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 用户通知表，存储评论、点赞、关注、系统公告等站内消息
 */
@TableName("forum_notification")
public class ForumNotification {

    /**
     * 通知主键ID，系统内部唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 通知接收人用户ID，关联campus_user.id
     */
    @TableField("receiver_id")
    private Long receiverId;

    /**
     * 通知触发人用户ID，系统通知时可为空，关联campus_user.id
     */
    @TableField("sender_id")
    private Long senderId;

    /**
     * 通知类型：1评论回复，2帖子点赞，3评论点赞，4关注提醒，5系统公告，6举报处理
     */
    @TableField("notification_type")
    private Integer notificationType;

    /**
     * 通知标题，用于消息列表展示
     */
    @TableField("title")
    private String title;

    /**
     * 通知内容，描述消息详情
     */
    @TableField("content")
    private String content;

    /**
     * 关联业务类型：1帖子，2评论，3用户，4举报；系统公告可为空
     */
    @TableField("related_type")
    private Integer relatedType;

    /**
     * 关联业务ID，根据related_type指向对应业务数据
     */
    @TableField("related_id")
    private Long relatedId;

    /**
     * 是否已读：0未读，1已读
     */
    @TableField("is_read")
    private Integer isRead;

    /**
     * 阅读时间，用户查看通知后记录
     */
    @TableField("read_time")
    private LocalDateTime readTime;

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

    public Integer getNotificationType() {
        return notificationType;
    }

    public void setNotificationType(Integer notificationType) {
        this.notificationType = notificationType;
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

    public Integer getIsRead() {
        return isRead;
    }

    public void setIsRead(Integer isRead) {
        this.isRead = isRead;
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
