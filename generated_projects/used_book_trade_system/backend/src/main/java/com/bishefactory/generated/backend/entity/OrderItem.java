package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 订单明细表，记录订单中每本二手书的价格快照和购买数量
 */
@TableName("order_item")
public class OrderItem {

    /**
     * 订单明细主键ID，系统自动生成，唯一标识订单中的一本图书明细
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 所属订单ID，关联trade_order.id
     */
    @TableField("order_id")
    private Long orderId;

    /**
     * 购买图书ID，关联book.id
     */
    @TableField("book_id")
    private Long bookId;

    /**
     * 卖家用户ID，关联sys_user.id，冗余用于统计卖家销量
     */
    @TableField("seller_id")
    private Long sellerId;

    /**
     * 下单时图书标题快照，避免后续图书改名影响历史订单
     */
    @TableField("book_title")
    private String bookTitle;

    /**
     * 下单时图书封面快照，用于订单列表展示
     */
    @TableField("book_cover_url")
    private String bookCoverUrl;

    /**
     * 下单时单价，单位元，保存价格快照
     */
    @TableField("unit_price")
    private BigDecimal unitPrice;

    /**
     * 购买数量，必须大于0
     */
    @TableField("quantity")
    private Integer quantity;

    /**
     * 明细小计金额，单位元，等于unit_price乘quantity
     */
    @TableField("subtotal_amount")
    private BigDecimal subtotalAmount;

    /**
     * 创建时间，记录订单明细生成时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录订单明细最近一次修改时间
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

    public Long getSellerId() {
        return sellerId;
    }

    public void setSellerId(Long sellerId) {
        this.sellerId = sellerId;
    }

    public String getBookTitle() {
        return bookTitle;
    }

    public void setBookTitle(String bookTitle) {
        this.bookTitle = bookTitle;
    }

    public String getBookCoverUrl() {
        return bookCoverUrl;
    }

    public void setBookCoverUrl(String bookCoverUrl) {
        this.bookCoverUrl = bookCoverUrl;
    }

    public BigDecimal getUnitPrice() {
        return unitPrice;
    }

    public void setUnitPrice(BigDecimal unitPrice) {
        this.unitPrice = unitPrice;
    }

    public Integer getQuantity() {
        return quantity;
    }

    public void setQuantity(Integer quantity) {
        this.quantity = quantity;
    }

    public BigDecimal getSubtotalAmount() {
        return subtotalAmount;
    }

    public void setSubtotalAmount(BigDecimal subtotalAmount) {
        this.subtotalAmount = subtotalAmount;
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
