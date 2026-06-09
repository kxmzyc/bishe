package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDate;
import java.time.LocalDateTime;

/**
 * 图书副本表，存储每一本实体馆藏图书的状态和位置
 */
@TableName("book_copy")
public class BookCopy {

    /**
     * 图书副本主键ID，唯一标识馆内一本具体可借阅图书
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 图书ID，关联book.id，表示该副本对应的书目
     */
    @TableField("book_id")
    private Long bookId;

    /**
     * 馆藏条码号或副本编号，每一本实体书唯一，用于扫码借还
     */
    @TableField("copy_code")
    private String copyCode;

    /**
     * 馆藏位置，例如A区-3层-2架，用于读者查找图书
     */
    @TableField("location")
    private String location;

    /**
     * 入馆日期，记录该副本进入馆藏的日期
     */
    @TableField("acquisition_date")
    private LocalDate acquisitionDate;

    /**
     * 副本状态：1在馆可借，2借出，3维修，4丢失，5下架
     */
    @TableField("status")
    private Integer status;

    /**
     * 副本备注，记录破损、调拨等特殊说明
     */
    @TableField("remark")
    private String remark;

    /**
     * 创建时间，记录图书副本首次入库时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录图书副本最近一次修改时间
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

    public Long getBookId() {
        return bookId;
    }

    public void setBookId(Long bookId) {
        this.bookId = bookId;
    }

    public String getCopyCode() {
        return copyCode;
    }

    public void setCopyCode(String copyCode) {
        this.copyCode = copyCode;
    }

    public String getLocation() {
        return location;
    }

    public void setLocation(String location) {
        this.location = location;
    }

    public LocalDate getAcquisitionDate() {
        return acquisitionDate;
    }

    public void setAcquisitionDate(LocalDate acquisitionDate) {
        this.acquisitionDate = acquisitionDate;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
    }

    public String getRemark() {
        return remark;
    }

    public void setRemark(String remark) {
        this.remark = remark;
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
