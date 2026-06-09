package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 罚款记录表，记录逾期、损坏、丢失等产生的费用及缴费状态
 */
@TableName("fine_record")
public class FineRecord {

    /**
     * 罚款记录主键ID，唯一标识一条逾期或损坏赔偿记录
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 借阅记录ID，关联borrow_record.id，表示罚款来源的借阅业务
     */
    @TableField("borrow_id")
    private Long borrowId;

    /**
     * 用户ID，关联sys_user.id，表示需要缴纳罚款的读者
     */
    @TableField("user_id")
    private Long userId;

    /**
     * 罚款类型：1逾期罚款，2图书损坏，3图书丢失
     */
    @TableField("fine_type")
    private Integer fineType;

    /**
     * 罚款金额，单位元，应大于等于0
     */
    @TableField("amount")
    private BigDecimal amount;

    /**
     * 已支付金额，单位元，用于支持部分缴费记录
     */
    @TableField("paid_amount")
    private BigDecimal paidAmount;

    /**
     * 缴费状态：1未支付，2部分支付，3已支付，4已免除
     */
    @TableField("status")
    private Integer status;

    /**
     * 生成时间，记录罚款产生的时间
     */
    @TableField("generate_time")
    private LocalDateTime generateTime;

    /**
     * 支付完成时间，未支付或未完成支付时为空
     */
    @TableField("pay_time")
    private LocalDateTime payTime;

    /**
     * 罚款备注，记录罚款原因、减免说明或支付流水号
     */
    @TableField("remark")
    private String remark;

    /**
     * 创建时间，记录罚款记录首次创建时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 更新时间，记录罚款记录最近一次修改时间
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

    public Long getBorrowId() {
        return borrowId;
    }

    public void setBorrowId(Long borrowId) {
        this.borrowId = borrowId;
    }

    public Long getUserId() {
        return userId;
    }

    public void setUserId(Long userId) {
        this.userId = userId;
    }

    public Integer getFineType() {
        return fineType;
    }

    public void setFineType(Integer fineType) {
        this.fineType = fineType;
    }

    public BigDecimal getAmount() {
        return amount;
    }

    public void setAmount(BigDecimal amount) {
        this.amount = amount;
    }

    public BigDecimal getPaidAmount() {
        return paidAmount;
    }

    public void setPaidAmount(BigDecimal paidAmount) {
        this.paidAmount = paidAmount;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
    }

    public LocalDateTime getGenerateTime() {
        return generateTime;
    }

    public void setGenerateTime(LocalDateTime generateTime) {
        this.generateTime = generateTime;
    }

    public LocalDateTime getPayTime() {
        return payTime;
    }

    public void setPayTime(LocalDateTime payTime) {
        this.payTime = payTime;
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
