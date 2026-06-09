package com.bishefactory.generated.backend.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 处方明细表，记录处方中每一种药品的用法用量和金额信息
 */
@TableName("prescription_item")
public class PrescriptionItem {

    /**
     * 处方明细主键ID
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 处方主表ID
     */
    @TableField("prescription_id")
    private Long prescriptionId;

    /**
     * 药品ID
     */
    @TableField("medicine_id")
    private Long medicineId;

    /**
     * 开方时药品名称快照，避免药品字典变更影响历史处方展示
     */
    @TableField("medicine_name")
    private String medicineName;

    /**
     * 开方时药品规格快照
     */
    @TableField("specification")
    private String specification;

    /**
     * 单次用量，如一次1片、一次5ml
     */
    @TableField("dosage")
    private String dosage;

    /**
     * 用药频次，如每日三次、睡前一次
     */
    @TableField("frequency")
    private String frequency;

    /**
     * 用药方式，如口服、外用、静脉滴注
     */
    @TableField("usage_method")
    private String usageMethod;

    /**
     * 用药天数
     */
    @TableField("days")
    private Integer days;

    /**
     * 开药数量
     */
    @TableField("quantity")
    private Integer quantity;

    /**
     * 开方时药品单价，单位元
     */
    @TableField("unit_price")
    private BigDecimal unitPrice;

    /**
     * 该药品明细金额，等于数量乘以单价
     */
    @TableField("amount")
    private BigDecimal amount;

    /**
     * 单项药品备注，如饭后服用、忌酒等
     */
    @TableField("remark")
    private String remark;

    /**
     * 记录创建时间
     */
    @TableField("create_time")
    private LocalDateTime createTime;

    /**
     * 记录最后更新时间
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

    public Long getPrescriptionId() {
        return prescriptionId;
    }

    public void setPrescriptionId(Long prescriptionId) {
        this.prescriptionId = prescriptionId;
    }

    public Long getMedicineId() {
        return medicineId;
    }

    public void setMedicineId(Long medicineId) {
        this.medicineId = medicineId;
    }

    public String getMedicineName() {
        return medicineName;
    }

    public void setMedicineName(String medicineName) {
        this.medicineName = medicineName;
    }

    public String getSpecification() {
        return specification;
    }

    public void setSpecification(String specification) {
        this.specification = specification;
    }

    public String getDosage() {
        return dosage;
    }

    public void setDosage(String dosage) {
        this.dosage = dosage;
    }

    public String getFrequency() {
        return frequency;
    }

    public void setFrequency(String frequency) {
        this.frequency = frequency;
    }

    public String getUsageMethod() {
        return usageMethod;
    }

    public void setUsageMethod(String usageMethod) {
        this.usageMethod = usageMethod;
    }

    public Integer getDays() {
        return days;
    }

    public void setDays(Integer days) {
        this.days = days;
    }

    public Integer getQuantity() {
        return quantity;
    }

    public void setQuantity(Integer quantity) {
        this.quantity = quantity;
    }

    public BigDecimal getUnitPrice() {
        return unitPrice;
    }

    public void setUnitPrice(BigDecimal unitPrice) {
        this.unitPrice = unitPrice;
    }

    public BigDecimal getAmount() {
        return amount;
    }

    public void setAmount(BigDecimal amount) {
        this.amount = amount;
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
