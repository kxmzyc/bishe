package com.bishefactory.generated.backend.business;

/**
 * Request skeleton for Paper composition validation for duplicate questions, question type quota, total score, and subject consistency..
 */
public class PaperCompositionValidationRequest {

    private Long businessId;
    private String remark;

    public Long getBusinessId() {
        return businessId;
    }

    public void setBusinessId(Long businessId) {
        this.businessId = businessId;
    }

    public String getRemark() {
        return remark;
    }

    public void setRemark(String remark) {
        this.remark = remark;
    }
}
