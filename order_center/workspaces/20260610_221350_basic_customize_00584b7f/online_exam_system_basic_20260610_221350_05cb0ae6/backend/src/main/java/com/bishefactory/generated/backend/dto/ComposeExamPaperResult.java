package com.bishefactory.generated.backend.dto;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public class ComposeExamPaperResult {

    private boolean valid;
    private Long paperId;
    private Long subjectId;
    private BigDecimal actualTotalScore = BigDecimal.ZERO;
    private int questionCount;
    private Map<Integer, Integer> typeCounts = new LinkedHashMap<>();
    private List<String> errors = new ArrayList<>();
    private List<String> warnings = new ArrayList<>();

    public boolean isValid() {
        return valid;
    }

    public void setValid(boolean valid) {
        this.valid = valid;
    }

    public Long getPaperId() {
        return paperId;
    }

    public void setPaperId(Long paperId) {
        this.paperId = paperId;
    }

    public Long getSubjectId() {
        return subjectId;
    }

    public void setSubjectId(Long subjectId) {
        this.subjectId = subjectId;
    }

    public BigDecimal getActualTotalScore() {
        return actualTotalScore;
    }

    public void setActualTotalScore(BigDecimal actualTotalScore) {
        this.actualTotalScore = actualTotalScore;
    }

    public int getQuestionCount() {
        return questionCount;
    }

    public void setQuestionCount(int questionCount) {
        this.questionCount = questionCount;
    }

    public Map<Integer, Integer> getTypeCounts() {
        return typeCounts;
    }

    public void setTypeCounts(Map<Integer, Integer> typeCounts) {
        this.typeCounts = typeCounts;
    }

    public List<String> getErrors() {
        return errors;
    }

    public void setErrors(List<String> errors) {
        this.errors = errors;
    }

    public List<String> getWarnings() {
        return warnings;
    }

    public void setWarnings(List<String> warnings) {
        this.warnings = warnings;
    }
}
