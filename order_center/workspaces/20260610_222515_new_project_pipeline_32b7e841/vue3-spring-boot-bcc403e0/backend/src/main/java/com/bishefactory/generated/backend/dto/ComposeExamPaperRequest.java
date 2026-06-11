package com.bishefactory.generated.backend.dto;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

public class ComposeExamPaperRequest {

    private String paperName;
    private Long subjectId;
    private Long creatorId;
    private BigDecimal expectedTotalScore;
    private BigDecimal passScore;
    private Integer paperType;
    private Integer status;
    private String description;
    private Map<Integer, Integer> typeQuotas;
    private List<QuestionItem> questions = new ArrayList<>();

    public String getPaperName() {
        return paperName;
    }

    public void setPaperName(String paperName) {
        this.paperName = paperName;
    }

    public Long getSubjectId() {
        return subjectId;
    }

    public void setSubjectId(Long subjectId) {
        this.subjectId = subjectId;
    }

    public Long getCreatorId() {
        return creatorId;
    }

    public void setCreatorId(Long creatorId) {
        this.creatorId = creatorId;
    }

    public BigDecimal getExpectedTotalScore() {
        return expectedTotalScore;
    }

    public void setExpectedTotalScore(BigDecimal expectedTotalScore) {
        this.expectedTotalScore = expectedTotalScore;
    }

    public BigDecimal getPassScore() {
        return passScore;
    }

    public void setPassScore(BigDecimal passScore) {
        this.passScore = passScore;
    }

    public Integer getPaperType() {
        return paperType;
    }

    public void setPaperType(Integer paperType) {
        this.paperType = paperType;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
    }

    public String getDescription() {
        return description;
    }

    public void setDescription(String description) {
        this.description = description;
    }

    public Map<Integer, Integer> getTypeQuotas() {
        return typeQuotas;
    }

    public void setTypeQuotas(Map<Integer, Integer> typeQuotas) {
        this.typeQuotas = typeQuotas;
    }

    public List<QuestionItem> getQuestions() {
        return questions;
    }

    public void setQuestions(List<QuestionItem> questions) {
        this.questions = questions;
    }

    public static class QuestionItem {
        private Long questionId;
        private BigDecimal questionScore;
        private Integer sortOrder;

        public Long getQuestionId() {
            return questionId;
        }

        public void setQuestionId(Long questionId) {
            this.questionId = questionId;
        }

        public BigDecimal getQuestionScore() {
            return questionScore;
        }

        public void setQuestionScore(BigDecimal questionScore) {
            this.questionScore = questionScore;
        }

        public Integer getSortOrder() {
            return sortOrder;
        }

        public void setSortOrder(Integer sortOrder) {
            this.sortOrder = sortOrder;
        }
    }
}
