package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 帖子评论表，存储帖子一级评论和评论回复数据
 */
@TableName("forum_comment")
public class ForumComment {

    /**
     * 评论主键ID，系统内部唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 所属帖子ID，关联forum_post.id
     */
    @TableField("post_id")
    private Long postId;

    /**
     * 评论用户ID，关联campus_user.id
     */
    @TableField("user_id")
    private Long userId;

    /**
     * 父评论ID，用于楼中楼回复；为空表示一级评论
     */
    @TableField("parent_id")
    private Long parentId;

    /**
     * 被回复用户ID，用于展示回复对象和发送通知
     */
    @TableField("reply_to_user_id")
    private Long replyToUserId;

    /**
     * 评论内容，存储用户对帖子或评论的回复文本
     */
    @TableField("content")
    private String content;

    /**
     * 评论状态：1正常，2待审核，3审核拒绝，4已隐藏
     */
    @TableField("status")
    private Integer status;

    /**
     * 评论点赞数量，点赞或取消点赞时维护
     */
    @TableField("like_count")
    private Integer likeCount;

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

    public Long getPostId() {
        return postId;
    }

    public void setPostId(Long postId) {
        this.postId = postId;
    }

    public Long getUserId() {
        return userId;
    }

    public void setUserId(Long userId) {
        this.userId = userId;
    }

    public Long getParentId() {
        return parentId;
    }

    public void setParentId(Long parentId) {
        this.parentId = parentId;
    }

    public Long getReplyToUserId() {
        return replyToUserId;
    }

    public void setReplyToUserId(Long replyToUserId) {
        this.replyToUserId = replyToUserId;
    }

    public String getContent() {
        return content;
    }

    public void setContent(String content) {
        this.content = content;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
    }

    public Integer getLikeCount() {
        return likeCount;
    }

    public void setLikeCount(Integer likeCount) {
        this.likeCount = likeCount;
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
