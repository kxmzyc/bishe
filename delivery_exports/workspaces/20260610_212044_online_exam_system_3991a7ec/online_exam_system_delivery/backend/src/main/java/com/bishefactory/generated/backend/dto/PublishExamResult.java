package com.bishefactory.generated.backend.dto;

import java.util.ArrayList;
import java.util.List;

public class PublishExamResult {

    private boolean valid;
    private Long examId;
    private Long paperId;
    private Long subjectId;
    private int assignedStudentCount;
    private List<Long> assignedStudentIds = new ArrayList<>();
    private List<String> errors = new ArrayList<>();
    private List<String> warnings = new ArrayList<>();

    public boolean isValid() {
        return valid;
    }

    public void setValid(boolean valid) {
        this.valid = valid;
    }

    public Long getExamId() {
        return examId;
    }

    public void setExamId(Long examId) {
        this.examId = examId;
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

    public int getAssignedStudentCount() {
        return assignedStudentCount;
    }

    public void setAssignedStudentCount(int assignedStudentCount) {
        this.assignedStudentCount = assignedStudentCount;
    }

    public List<Long> getAssignedStudentIds() {
        return assignedStudentIds;
    }

    public void setAssignedStudentIds(List<Long> assignedStudentIds) {
        this.assignedStudentIds = assignedStudentIds;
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
