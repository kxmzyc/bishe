package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 菜品与店铺评价表，存储顾客对已完成订单的评分、文字评价和商家回复
 */
@TableName("dish_review")
public class DishReview {

    /**
     * 评价主键ID，用户评价记录的唯一标识
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 订单ID，关联order_info.id，一个订单完成后可评价一次
     */
    @TableField("order_id")
    private Long orderId;

    /**
     * 评价用户ID，关联sys_user.id，表示评价由哪个顾客发布
     */
    @TableField("user_id")
    private Long userId;

    /**
     * 被评价店铺ID，关联shop.id，用于店铺评分统计
     */
    @TableField("shop_id")
    private Long shopId;

    /**
     * 综合评分，1到5分，分数越高表示越满意
     */
    @TableField("rating")
    private Integer rating;

    /**
     * 口味评分，1到5分，允许为空表示用户未单独评分
     */
    @TableField("taste_score")
    private Integer tasteScore;

    /**
     * 配送评分，1到5分，允许为空表示用户未单独评分
     */
    @TableField("delivery_score")
    private Integer deliveryScore;

    /**
     * 评价文字内容，用于展示顾客对菜品、服务和配送的反馈
     */
    @TableField("content")
    private String content;

    /**
     * 评价图片地址集合，多个图片地址使用英文逗号分隔
     */
    @TableField("image_urls")
    private String imageUrls;

    /**
     * 商家回复内容，用于商家对用户评价进行解释或致谢
     */
    @TableField("reply_content")
    private String replyContent;

    /**
     * 商家回复时间，未回复时为空
     */
    @TableField("reply_time")
    private LocalDateTime replyTime;

    /**
     * 评价状态：0隐藏，1展示
     */
    @TableField("review_status")
    private Integer reviewStatus;

    /**
     * 创建时间，记录数据首次写入时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录数据最后一次修改时间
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

    public Long getOrderId() {
        return orderId;
    }

    public void setOrderId(Long orderId) {
        this.orderId = orderId;
    }

    public Long getUserId() {
        return userId;
    }

    public void setUserId(Long userId) {
        this.userId = userId;
    }

    public Long getShopId() {
        return shopId;
    }

    public void setShopId(Long shopId) {
        this.shopId = shopId;
    }

    public Integer getRating() {
        return rating;
    }

    public void setRating(Integer rating) {
        this.rating = rating;
    }

    public Integer getTasteScore() {
        return tasteScore;
    }

    public void setTasteScore(Integer tasteScore) {
        this.tasteScore = tasteScore;
    }

    public Integer getDeliveryScore() {
        return deliveryScore;
    }

    public void setDeliveryScore(Integer deliveryScore) {
        this.deliveryScore = deliveryScore;
    }

    public String getContent() {
        return content;
    }

    public void setContent(String content) {
        this.content = content;
    }

    public String getImageUrls() {
        return imageUrls;
    }

    public void setImageUrls(String imageUrls) {
        this.imageUrls = imageUrls;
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

    public Integer getReviewStatus() {
        return reviewStatus;
    }

    public void setReviewStatus(Integer reviewStatus) {
        this.reviewStatus = reviewStatus;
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
