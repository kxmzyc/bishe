package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 内容举报表，记录用户对帖子、评论或用户的举报及处理结果
 */
@TableName("forum_report")
public class ForumReport {

    /**
     * 举报主键ID，系统内部唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 举报人用户ID，关联campus_user.id
     */
    @TableField("reporter_id")
    private Long reporterId;

    /**
     * 举报对象类型：1帖子，2评论，3用户
     */
    @TableField("target_type")
    private Integer targetType;

    /**
     * 举报对象ID，根据target_type对应帖子ID、评论ID或用户ID
     */
    @TableField("target_id")
    private Long targetId;

    /**
     * 举报原因类型：1垃圾广告，2不友善言论，3违法违规，4涉黄涉暴，5其他
     */
    @TableField("reason_type")
    private Integer reasonType;

    /**
     * 举报补充说明，用户填写的详细举报原因
     */
    @TableField("reason_detail")
    private String reasonDetail;

    /**
     * 举报证据图片或附件地址，可为空
     */
    @TableField("evidence_url")
    private String evidenceUrl;

    /**
     * 处理状态：1待处理，2处理中，3已处理，4已驳回
     */
    @TableField("status")
    private Integer status;

    /**
     * 处理人用户ID，通常为管理员，关联campus_user.id
     */
    @TableField("handler_id")
    private Long handlerId;

    /**
     * 处理时间，管理员完成举报处理时记录
     */
    @TableField("handle_time")
    private LocalDateTime handleTime;

    /**
     * 处理结果说明，例如删除内容、禁用用户或驳回原因
     */
    @TableField("handle_result")
    private String handleResult;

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

    public Long getReporterId() {
        return reporterId;
    }

    public void setReporterId(Long reporterId) {
        this.reporterId = reporterId;
    }

    public Integer getTargetType() {
        return targetType;
    }

    public void setTargetType(Integer targetType) {
        this.targetType = targetType;
    }

    public Long getTargetId() {
        return targetId;
    }

    public void setTargetId(Long targetId) {
        this.targetId = targetId;
    }

    public Integer getReasonType() {
        return reasonType;
    }

    public void setReasonType(Integer reasonType) {
        this.reasonType = reasonType;
    }

    public String getReasonDetail() {
        return reasonDetail;
    }

    public void setReasonDetail(String reasonDetail) {
        this.reasonDetail = reasonDetail;
    }

    public String getEvidenceUrl() {
        return evidenceUrl;
    }

    public void setEvidenceUrl(String evidenceUrl) {
        this.evidenceUrl = evidenceUrl;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
    }

    public Long getHandlerId() {
        return handlerId;
    }

    public void setHandlerId(Long handlerId) {
        this.handlerId = handlerId;
    }

    public LocalDateTime getHandleTime() {
        return handleTime;
    }

    public void setHandleTime(LocalDateTime handleTime) {
        this.handleTime = handleTime;
    }

    public String getHandleResult() {
        return handleResult;
    }

    public void setHandleResult(String handleResult) {
        this.handleResult = handleResult;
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
