package com.bishefactory.generated.backend.dto;

import java.util.LinkedHashMap;
import java.util.Map;

public class InterviewSchedulingThatRejectsDuplicateTimeSlotsRequest {

    private Long pathId;
    private String action;
    private Map<String, Object> payload = new LinkedHashMap<>();
    private Map<String, String> params = new LinkedHashMap<>();

    public Long getPathId() {
        return pathId;
    }

    public void setPathId(Long pathId) {
        this.pathId = pathId;
    }

    public String getAction() {
        return action;
    }

    public void setAction(String action) {
        this.action = action;
    }

    public Map<String, Object> getPayload() {
        return payload;
    }

    public void setPayload(Map<String, Object> payload) {
        this.payload = payload;
    }

    public Map<String, String> getParams() {
        return params;
    }

    public void setParams(Map<String, String> params) {
        this.params = params;
    }
}
