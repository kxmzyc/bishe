package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 交易评价表，记录买家完成订单后对图书和卖家的评价信息
 */
@TableName("review")
public class Review {

    /**
     * 评价主键ID，系统自动生成，唯一标识一条交易评价
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 所属订单ID，关联trade_order.id
     */
    @TableField("order_id")
    private Long orderId;

    /**
     * 被评价图书ID，关联book.id
     */
    @TableField("book_id")
    private Long bookId;

    /**
     * 评价人用户ID，关联sys_user.id，通常为买家
     */
    @TableField("buyer_id")
    private Long buyerId;

    /**
     * 被评价卖家用户ID，关联sys_user.id
     */
    @TableField("seller_id")
    private Long sellerId;

    /**
     * 评分：1至5分，分数越高表示交易体验越好
     */
    @TableField("score")
    private Integer score;

    /**
     * 评价内容，买家对图书成色、发货速度、卖家服务等进行描述
     */
    @TableField("content")
    private String content;

    /**
     * 卖家回复内容，可用于解释或感谢买家评价
     */
    @TableField("reply_content")
    private String replyContent;

    /**
     * 卖家回复时间
     */
    @TableField("reply_time")
    private LocalDateTime replyTime;

    /**
     * 评价状态：0隐藏，1展示
     */
    @TableField("status")
    private Integer status;

    /**
     * 创建时间，记录买家提交评价的时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录评价或回复最近一次修改时间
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

    public Long getOrderId() {
        return orderId;
    }

    public void setOrderId(Long orderId) {
        this.orderId = orderId;
    }

    public Long getBookId() {
        return bookId;
    }

    public void setBookId(Long bookId) {
        this.bookId = bookId;
    }

    public Long getBuyerId() {
        return buyerId;
    }

    public void setBuyerId(Long buyerId) {
        this.buyerId = buyerId;
    }

    public Long getSellerId() {
        return sellerId;
    }

    public void setSellerId(Long sellerId) {
        this.sellerId = sellerId;
    }

    public Integer getScore() {
        return score;
    }

    public void setScore(Integer score) {
        this.score = score;
    }

    public String getContent() {
        return content;
    }

    public void setContent(String content) {
        this.content = content;
    }

    public String getReplyContent() {
        return replyContent;
    }

    public void setReplyContent(String replyContent) {
        this.replyContent = replyContent;
    }

    public LocalDateTime getReplyTime() {
        return replyTime;
    }

    public void setReplyTime(LocalDateTime replyTime) {
        this.replyTime = replyTime;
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
