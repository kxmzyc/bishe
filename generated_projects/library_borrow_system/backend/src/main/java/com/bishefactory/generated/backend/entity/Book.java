package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;

/**
 * 图书书目表，存储图书的标准化书目信息，一条记录表示一种图书
 */
@TableName("book")
public class Book {

    /**
     * 图书主键ID，唯一标识一种图书书目
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 分类ID，关联book_category.id，表示图书所属分类
     */
    @TableField("category_id")
    private Long categoryId;

    /**
     * 出版社ID，关联publisher.id，表示图书所属出版社
     */
    @TableField("publisher_id")
    private Long publisherId;

    /**
     * ISBN编号，国际标准书号，同一种图书唯一
     */
    @TableField("isbn")
    private String isbn;

    /**
     * 图书名称，用于检索、展示和借阅记录回显
     */
    @TableField("book_name")
    private String bookName;

    /**
     * 作者名称，多作者可用顿号或逗号分隔
     */
    @TableField("author")
    private String author;

    /**
     * 译者名称，非译著可为空
     */
    @TableField("translator")
    private String translator;

    /**
     * 出版日期，用于展示图书出版时间
     */
    @TableField("publish_date")
    private LocalDate publishDate;

    /**
     * 图书定价，单位元，用于馆藏资产统计
     */
    @TableField("price")
    private BigDecimal price;

    /**
     * 图书页数，用于展示图书基本信息
     */
    @TableField("pages")
    private Integer pages;

    /**
     * 图书语言，例如中文、英文、日文
     */
    @TableField("language")
    private String language;

    /**
     * 图书简介，描述图书主要内容
     */
    @TableField("description")
    private String description;

    /**
     * 封面图片地址，存储前端可访问的图片URL或相对路径
     */
    @TableField("cover_url")
    private String coverUrl;

    /**
     * 书目状态：0下架，1上架
     */
    @TableField("status")
    private Integer status;

    /**
     * 创建时间，记录书目信息首次创建时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录书目信息最近一次修改时间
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

    public Long getPublisherId() {
        return publisherId;
    }

    public void setPublisherId(Long publisherId) {
        this.publisherId = publisherId;
    }

    public String getIsbn() {
        return isbn;
    }

    public void setIsbn(String isbn) {
        this.isbn = isbn;
    }

    public String getBookName() {
        return bookName;
    }

    public void setBookName(String bookName) {
        this.bookName = bookName;
    }

    public String getAuthor() {
        return author;
    }

    public void setAuthor(String author) {
        this.author = author;
    }

    public String getTranslator() {
        return translator;
    }

    public void setTranslator(String translator) {
        this.translator = translator;
    }

    public LocalDate getPublishDate() {
        return publishDate;
    }

    public void setPublishDate(LocalDate publishDate) {
        this.publishDate = publishDate;
    }

    public BigDecimal getPrice() {
        return price;
    }

    public void setPrice(BigDecimal price) {
        this.price = price;
    }

    public Integer getPages() {
        return pages;
    }

    public void setPages(Integer pages) {
        this.pages = pages;
    }

    public String getLanguage() {
        return language;
    }

    public void setLanguage(String language) {
        this.language = language;
    }

    public String getDescription() {
        return description;
    }

    public void setDescription(String description) {
        this.description = description;
    }

    public String getCoverUrl() {
        return coverUrl;
    }

    public void setCoverUrl(String coverUrl) {
        this.coverUrl = coverUrl;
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
