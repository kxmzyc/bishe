package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.time.LocalDateTime;

/**
 * 借阅记录表，记录读者借书、续借、归还及逾期等核心业务数据
 */
@TableName("borrow_record")
public class BorrowRecord {

    /**
     * 借阅记录主键ID，唯一标识一次借书到还书的业务过程
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 借阅用户ID，关联sys_user.id，表示办理借阅的读者
     */
    @TableField("user_id")
    private Long userId;

    /**
     * 图书ID，关联book.id，冗余保存书目信息便于统计和查询
     */
    @TableField("book_id")
    private Long bookId;

    /**
     * 图书副本ID，关联book_copy.id，表示被借出的具体实体书
     */
    @TableField("copy_id")
    private Long copyId;

    /**
     * 借出时间，记录管理员或系统办理借书的时间
     */
    @TableField("borrow_time")
    private LocalDateTime borrowTime;

    /**
     * 应还时间，根据借阅规则计算得到，用于逾期判断
     */
    @TableField("due_time")
    private LocalDateTime dueTime;

    /**
     * 实际归还时间，未归还时为空
     */
    @TableField("return_time")
    private LocalDateTime returnTime;

    /**
     * 续借次数，用于限制读者对同一本书的续借次数
     */
    @TableField("renew_count")
    private Integer renewCount;

    /**
     * 借阅状态：1借阅中，2已归还，3已逾期，4丢失
     */
    @TableField("status")
    private Integer status;

    /**
     * 经办管理员ID，关联sys_user.id，记录办理借阅或归还的管理员
     */
    @TableField("operator_id")
    private Long operatorId;

    /**
     * 借阅备注，记录特殊借阅、损坏说明等信息
     */
    @TableField("remark")
    private String remark;

    /**
     * 创建时间，记录借阅记录首次创建时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录借阅记录最近一次修改时间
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

    public Long getUserId() {
        return userId;
    }

    public void setUserId(Long userId) {
        this.userId = userId;
    }

    public Long getBookId() {
        return bookId;
    }

    public void setBookId(Long bookId) {
        this.bookId = bookId;
    }

    public Long getCopyId() {
        return copyId;
    }

    public void setCopyId(Long copyId) {
        this.copyId = copyId;
    }

    public LocalDateTime getBorrowTime() {
        return borrowTime;
    }

    public void setBorrowTime(LocalDateTime borrowTime) {
        this.borrowTime = borrowTime;
    }

    public LocalDateTime getDueTime() {
        return dueTime;
    }

    public void setDueTime(LocalDateTime dueTime) {
        this.dueTime = dueTime;
    }

    public LocalDateTime getReturnTime() {
        return returnTime;
    }

    public void setReturnTime(LocalDateTime returnTime) {
        this.returnTime = returnTime;
    }

    public Integer getRenewCount() {
        return renewCount;
    }

    public void setRenewCount(Integer renewCount) {
        this.renewCount = renewCount;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
    }

    public Long getOperatorId() {
        return operatorId;
    }

    public void setOperatorId(Long operatorId) {
        this.operatorId = operatorId;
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
