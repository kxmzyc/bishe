package com.bishefactory.generated.backend.dto;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public class InterviewSchedulingThatRejectsDuplicateTimeSlotsResult {

    private boolean accepted;
    private String projectSlug = "campus_recruitment_system";
    private String featureSlug = "interview-scheduling-that-rejects-duplicate-time-slots";
    private String apiFocus = "POST /api/interviews/schedule";
    private String acceptanceCheck = "Conflicting interview time slots are rejected.";
    private LocalDateTime handledAt = LocalDateTime.now();
    private Map<String, Object> data = new LinkedHashMap<>();
    private List<String> errors = new ArrayList<>();
    private List<String> warnings = new ArrayList<>();

    public boolean isAccepted() {
        return accepted;
    }

    public void setAccepted(boolean accepted) {
        this.accepted = accepted;
    }

    public String getProjectSlug() {
        return projectSlug;
    }

    public void setProjectSlug(String projectSlug) {
        this.projectSlug = projectSlug;
    }

    public String getFeatureSlug() {
        return featureSlug;
    }

    public void setFeatureSlug(String featureSlug) {
        this.featureSlug = featureSlug;
    }

    public String getApiFocus() {
        return apiFocus;
    }

    public void setApiFocus(String apiFocus) {
        this.apiFocus = apiFocus;
    }

    public String getAcceptanceCheck() {
        return acceptanceCheck;
    }

    public void setAcceptanceCheck(String acceptanceCheck) {
        this.acceptanceCheck = acceptanceCheck;
    }

    public LocalDateTime getHandledAt() {
        return handledAt;
    }

    public void setHandledAt(LocalDateTime handledAt) {
        this.handledAt = handledAt;
    }

    public Map<String, Object> getData() {
        return data;
    }

    public void setData(Map<String, Object> data) {
        this.data = data;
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
