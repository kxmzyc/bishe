package com.bishefactory.generated.backend.dto;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.List;

public class ExamScoreStatResult {

    private int examCount;
    private int assignedStudentCount;
    private int submittedStudentCount;
    private BigDecimal averageScore = BigDecimal.ZERO;
    private BigDecimal highestScore = BigDecimal.ZERO;
    private BigDecimal passRate = BigDecimal.ZERO;
    private List<ExamScoreItem> exams = new ArrayList<>();
    private List<ClassScoreItem> classes = new ArrayList<>();

    public int getExamCount() { return examCount; }
    public void setExamCount(int examCount) { this.examCount = examCount; }
    public int getAssignedStudentCount() { return assignedStudentCount; }
    public void setAssignedStudentCount(int assignedStudentCount) { this.assignedStudentCount = assignedStudentCount; }
    public int getSubmittedStudentCount() { return submittedStudentCount; }
    public void setSubmittedStudentCount(int submittedStudentCount) { this.submittedStudentCount = submittedStudentCount; }
    public BigDecimal getAverageScore() { return averageScore; }
    public void setAverageScore(BigDecimal averageScore) { this.averageScore = averageScore; }
    public BigDecimal getHighestScore() { return highestScore; }
    public void setHighestScore(BigDecimal highestScore) { this.highestScore = highestScore; }
    public BigDecimal getPassRate() { return passRate; }
    public void setPassRate(BigDecimal passRate) { this.passRate = passRate; }
    public List<ExamScoreItem> getExams() { return exams; }
    public void setExams(List<ExamScoreItem> exams) { this.exams = exams; }
    public List<ClassScoreItem> getClasses() { return classes; }
    public void setClasses(List<ClassScoreItem> classes) { this.classes = classes; }

    public static class ExamScoreItem {
        private Long examId;
        private String examName;
        private Long subjectId;
        private int assignedCount;
        private int submittedCount;
        private BigDecimal averageScore = BigDecimal.ZERO;
        private BigDecimal highestScore = BigDecimal.ZERO;
        private BigDecimal passRate = BigDecimal.ZERO;

        public Long getExamId() { return examId; }
        public void setExamId(Long examId) { this.examId = examId; }
        public String getExamName() { return examName; }
        public void setExamName(String examName) { this.examName = examName; }
        public Long getSubjectId() { return subjectId; }
        public void setSubjectId(Long subjectId) { this.subjectId = subjectId; }
        public int getAssignedCount() { return assignedCount; }
        public void setAssignedCount(int assignedCount) { this.assignedCount = assignedCount; }
        public int getSubmittedCount() { return submittedCount; }
        public void setSubmittedCount(int submittedCount) { this.submittedCount = submittedCount; }
        public BigDecimal getAverageScore() { return averageScore; }
        public void setAverageScore(BigDecimal averageScore) { this.averageScore = averageScore; }
        public BigDecimal getHighestScore() { return highestScore; }
        public void setHighestScore(BigDecimal highestScore) { this.highestScore = highestScore; }
        public BigDecimal getPassRate() { return passRate; }
        public void setPassRate(BigDecimal passRate) { this.passRate = passRate; }
    }

    public static class ClassScoreItem {
        private Long classId;
        private int assignedCount;
        private int submittedCount;
        private BigDecimal averageScore = BigDecimal.ZERO;
        private BigDecimal highestScore = BigDecimal.ZERO;
        private BigDecimal passRate = BigDecimal.ZERO;

        public Long getClassId() { return classId; }
        public void setClassId(Long classId) { this.classId = classId; }
        public int getAssignedCount() { return assignedCount; }
        public void setAssignedCount(int assignedCount) { this.assignedCount = assignedCount; }
        public int getSubmittedCount() { return submittedCount; }
        public void setSubmittedCount(int submittedCount) { this.submittedCount = submittedCount; }
        public BigDecimal getAverageScore() { return averageScore; }
        public void setAverageScore(BigDecimal averageScore) { this.averageScore = averageScore; }
        public BigDecimal getHighestScore() { return highestScore; }
        public void setHighestScore(BigDecimal highestScore) { this.highestScore = highestScore; }
        public BigDecimal getPassRate() { return passRate; }
        public void setPassRate(BigDecimal passRate) { this.passRate = passRate; }
    }
}
