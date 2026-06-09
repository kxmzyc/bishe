package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 二手书商品表，存储用户发布出售的图书基础信息和交易状态
 */
@TableName("book")
public class Book {

    /**
     * 图书主键ID，系统自动生成，唯一标识一本发布的二手书
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 卖家用户ID，关联sys_user.id，表示该书的发布者
     */
    @TableField("seller_id")
    private Long sellerId;

    /**
     * 图书分类ID，关联book_category.id
     */
    @TableField("category_id")
    private Long categoryId;

    /**
     * 图书标题，通常为书名或教材名称
     */
    @TableField("title")
    private String title;

    /**
     * 图书作者，可为空
     */
    @TableField("author")
    private String author;

    /**
     * 出版社名称，可为空
     */
    @TableField("publisher")
    private String publisher;

    /**
     * ISBN书号，用于精确识别图书版本
     */
    @TableField("isbn")
    private String isbn;

    /**
     * 图书原价，单位元，用于买家参考
     */
    @TableField("original_price")
    private BigDecimal originalPrice;

    /**
     * 二手出售价格，单位元，下单时以该价格生成订单明细
     */
    @TableField("sale_price")
    private BigDecimal salePrice;

    /**
     * 可售库存数量，普通二手书通常为1，教材批量出售可大于1
     */
    @TableField("stock")
    private Integer stock;

    /**
     * 成色等级：1全新，2九成新，3八成新，4七成新，5明显使用痕迹
     */
    @TableField("condition_level")
    private Integer conditionLevel;

    /**
     * 图书详情描述，包含划线、笔记、破损、附赠资料等说明
     */
    @TableField("description")
    private String description;

    /**
     * 所在校区或交易地点，便于同校线下交易
     */
    @TableField("campus")
    private String campus;

    /**
     * 浏览次数，用于热度统计
     */
    @TableField("view_count")
    private Integer viewCount;

    /**
     * 图书状态：0下架，1在售，2已售罄，3待审核，4审核不通过
     */
    @TableField("status")
    private Integer status;

    /**
     * 审核备注，管理员审核不通过时填写原因
     */
    @TableField("audit_remark")
    private String auditRemark;

    /**
     * 创建时间，记录图书首次发布的时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录图书信息最近一次修改时间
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

    public Long getSellerId() {
        return sellerId;
    }

    public void setSellerId(Long sellerId) {
        this.sellerId = sellerId;
    }

    public Long getCategoryId() {
        return categoryId;
    }

    public void setCategoryId(Long categoryId) {
        this.categoryId = categoryId;
    }

    public String getTitle() {
        return title;
    }

    public void setTitle(String title) {
        this.title = title;
    }

    public String getAuthor() {
        return author;
    }

    public void setAuthor(String author) {
        this.author = author;
    }

    public String getPublisher() {
        return publisher;
    }

    public void setPublisher(String publisher) {
        this.publisher = publisher;
    }

    public String getIsbn() {
        return isbn;
    }

    public void setIsbn(String isbn) {
        this.isbn = isbn;
    }

    public BigDecimal getOriginalPrice() {
        return originalPrice;
    }

    public void setOriginalPrice(BigDecimal originalPrice) {
        this.originalPrice = originalPrice;
    }

    public BigDecimal getSalePrice() {
        return salePrice;
    }

    public void setSalePrice(BigDecimal salePrice) {
        this.salePrice = salePrice;
    }

    public Integer getStock() {
        return stock;
    }

    public void setStock(Integer stock) {
        this.stock = stock;
    }

    public Integer getConditionLevel() {
        return conditionLevel;
    }

    public void setConditionLevel(Integer conditionLevel) {
        this.conditionLevel = conditionLevel;
    }

    public String getDescription() {
        return description;
    }

    public void setDescription(String description) {
        this.description = description;
    }

    public String getCampus() {
        return campus;
    }

    public void setCampus(String campus) {
        this.campus = campus;
    }

    public Integer getViewCount() {
        return viewCount;
    }

    public void setViewCount(Integer viewCount) {
        this.viewCount = viewCount;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
    }

    public String getAuditRemark() {
        return auditRemark;
    }

    public void setAuditRemark(String auditRemark) {
        this.auditRemark = auditRemark;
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
