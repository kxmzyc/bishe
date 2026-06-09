package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 公告通知表，记录宿舍管理系统发布的通知公告
 */
@TableName("notice")
public class Notice {

    /**
     * 主键ID，公告唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 公告标题
     */
    @TableField("title")
    private String title;

    /**
     * 公告内容，支持存储较长文本
     */
    @TableField("content")
    private String content;

    /**
     * 公告类型：1普通通知，2安全提醒，3缴费通知，4维修通知
     */
    @TableField("notice_type")
    private Integer noticeType;

    /**
     * 发布范围：1全部用户，2指定宿舍楼，3学生，4宿管
     */
    @TableField("target_type")
    private Integer targetType;

    /**
     * 目标宿舍楼ID，当发布范围为指定宿舍楼时关联dorm_building表主键
     */
    @TableField("target_building_id")
    private Long targetBuildingId;

    /**
     * 发布人用户ID，关联sys_user表主键
     */
    @TableField("publisher_user_id")
    private Long publisherUserId;

    /**
     * 发布时间，未发布时为空
     */
    @TableField("publish_time")
    private LocalDateTime publishTime;

    /**
     * 公告状态：0草稿，1已发布，2已撤回
     */
    @TableField("status")
    private Integer status;

    /**
     * 创建时间，记录公告创建时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录公告最后一次修改时间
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

    public Integer getNoticeType() {
        return noticeType;
    }

    public void setNoticeType(Integer noticeType) {
        this.noticeType = noticeType;
    }

    public Integer getTargetType() {
        return targetType;
    }

    public void setTargetType(Integer targetType) {
        this.targetType = targetType;
    }

    public Long getTargetBuildingId() {
        return targetBuildingId;
    }

    public void setTargetBuildingId(Long targetBuildingId) {
        this.targetBuildingId = targetBuildingId;
    }

    public Long getPublisherUserId() {
        return publisherUserId;
    }

    public void setPublisherUserId(Long publisherUserId) {
        this.publisherUserId = publisherUserId;
    }

    public LocalDateTime getPublishTime() {
        return publishTime;
    }

    public void setPublishTime(LocalDateTime publishTime) {
        this.publishTime = publishTime;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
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
