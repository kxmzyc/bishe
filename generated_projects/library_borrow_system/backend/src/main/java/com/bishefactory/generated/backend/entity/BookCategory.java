package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 图书分类表，维护图书的层级分类信息
 */
@TableName("book_category")
public class BookCategory {

    /**
     * 图书分类主键ID，唯一标识一个分类
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 父级分类ID，关联book_category.id，为空表示一级分类
     */
    @TableField("parent_id")
    private Long parentId;

    /**
     * 分类编码，例如TP、I247，用于分类快速检索和业务识别
     */
    @TableField("category_code")
    private String categoryCode;

    /**
     * 分类名称，例如计算机技术、文学小说
     */
    @TableField("category_name")
    private String categoryName;

    /**
     * 排序值，数值越小在页面展示越靠前
     */
    @TableField("sort_order")
    private Integer sortOrder;

    /**
     * 分类状态：0禁用，1启用
     */
    @TableField("status")
    private Integer status;

    /**
     * 创建时间，记录分类首次创建时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录分类最近一次修改时间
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

    public Long getParentId() {
        return parentId;
    }

    public void setParentId(Long parentId) {
        this.parentId = parentId;
    }

    public String getCategoryCode() {
        return categoryCode;
    }

    public void setCategoryCode(String categoryCode) {
        this.categoryCode = categoryCode;
    }

    public String getCategoryName() {
        return categoryName;
    }

    public void setCategoryName(String categoryName) {
        this.categoryName = categoryName;
    }

    public Integer getSortOrder() {
        return sortOrder;
    }

    public void setSortOrder(Integer sortOrder) {
        this.sortOrder = sortOrder;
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
