package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 论坛帖子表，存储用户发布的主题帖内容和统计数据
 */
@TableName("forum_post")
public class ForumPost {

    /**
     * 帖子主键ID，系统内部唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 所属板块ID，关联forum_category.id
     */
    @TableField("category_id")
    private Long categoryId;

    /**
     * 发帖用户ID，关联campus_user.id
     */
    @TableField("user_id")
    private Long userId;

    /**
     * 帖子标题，用于列表展示和搜索
     */
    @TableField("title")
    private String title;

    /**
     * 帖子摘要，通常由正文截取生成，用于列表简要展示
     */
    @TableField("summary")
    private String summary;

    /**
     * 帖子正文内容，支持富文本或Markdown转换后的内容
     */
    @TableField("content")
    private String content;

    /**
     * 帖子封面图片地址，可用于活动或公告类帖子展示
     */
    @TableField("cover_url")
    private String coverUrl;

    /**
     * 帖子类型：1普通帖，2求助帖，3公告帖，4活动帖
     */
    @TableField("post_type")
    private Integer postType;

    /**
     * 帖子状态：0草稿，1已发布，2待审核，3审核拒绝，4已下架
     */
    @TableField("status")
    private Integer status;

    /**
     * 是否置顶：0否，1是
     */
    @TableField("is_top")
    private Integer isTop;

    /**
     * 是否精华：0否，1是
     */
    @TableField("is_essence")
    private Integer isEssence;

    /**
     * 浏览次数，用户打开帖子详情时累加
     */
    @TableField("view_count")
    private Integer viewCount;

    /**
     * 评论数量，发评或删评时维护
     */
    @TableField("comment_count")
    private Integer commentCount;

    /**
     * 点赞数量，点赞或取消点赞时维护
     */
    @TableField("like_count")
    private Integer likeCount;

    /**
     * 收藏数量，收藏或取消收藏时维护
     */
    @TableField("favorite_count")
    private Integer favoriteCount;

    /**
     * 发布时间，草稿状态可为空
     */
    @TableField("publish_time")
    private LocalDateTime publishTime;

    /**
     * 最近回复时间，用于帖子列表按活跃度排序
     */
    @TableField("last_reply_time")
    private LocalDateTime lastReplyTime;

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

    public Long getCategoryId() {
        return categoryId;
    }

    public void setCategoryId(Long categoryId) {
        this.categoryId = categoryId;
    }

    public Long getUserId() {
        return userId;
    }

    public void setUserId(Long userId) {
        this.userId = userId;
    }

    public String getTitle() {
        return title;
    }

    public void setTitle(String title) {
        this.title = title;
    }

    public String getSummary() {
        return summary;
    }

    public void setSummary(String summary) {
        this.summary = summary;
    }

    public String getContent() {
        return content;
    }

    public void setContent(String content) {
        this.content = content;
    }

    public String getCoverUrl() {
        return coverUrl;
    }

    public void setCoverUrl(String coverUrl) {
        this.coverUrl = coverUrl;
    }

    public Integer getPostType() {
        return postType;
    }

    public void setPostType(Integer postType) {
        this.postType = postType;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
    }

    public Integer getIsTop() {
        return isTop;
    }

    public void setIsTop(Integer isTop) {
        this.isTop = isTop;
    }

    public Integer getIsEssence() {
        return isEssence;
    }

    public void setIsEssence(Integer isEssence) {
        this.isEssence = isEssence;
    }

    public Integer getViewCount() {
        return viewCount;
    }

    public void setViewCount(Integer viewCount) {
        this.viewCount = viewCount;
    }

    public Integer getCommentCount() {
        return commentCount;
    }

    public void setCommentCount(Integer commentCount) {
        this.commentCount = commentCount;
    }

    public Integer getLikeCount() {
        return likeCount;
    }

    public void setLikeCount(Integer likeCount) {
        this.likeCount = likeCount;
    }

    public Integer getFavoriteCount() {
        return favoriteCount;
    }

    public void setFavoriteCount(Integer favoriteCount) {
        this.favoriteCount = favoriteCount;
    }

    public LocalDateTime getPublishTime() {
        return publishTime;
    }

    public void setPublishTime(LocalDateTime publishTime) {
        this.publishTime = publishTime;
    }

    public LocalDateTime getLastReplyTime() {
        return lastReplyTime;
    }

    public void setLastReplyTime(LocalDateTime lastReplyTime) {
        this.lastReplyTime = lastReplyTime;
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
