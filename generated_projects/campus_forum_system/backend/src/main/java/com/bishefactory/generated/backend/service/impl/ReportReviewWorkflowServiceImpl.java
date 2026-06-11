package com.bishefactory.generated.backend.service.impl;

import com.bishefactory.generated.backend.dto.ReportReviewWorkflowRequest;
import com.bishefactory.generated.backend.dto.ReportReviewWorkflowResult;
import com.bishefactory.generated.backend.service.ReportReviewWorkflowService;
import java.time.LocalDateTime;
import org.springframework.stereotype.Service;

@Service
public class ReportReviewWorkflowServiceImpl implements ReportReviewWorkflowService {

    @Override
    public ReportReviewWorkflowResult execute(ReportReviewWorkflowRequest request) {
        ReportReviewWorkflowResult result = new ReportReviewWorkflowResult();
        if (request == null) {
            result.getErrors().add("Request body is required.");
            result.setAccepted(false);
            return result;
        }
        result.setAccepted(true);
        result.setHandledAt(LocalDateTime.now());
        result.getData().put("action", request.getAction());
        result.getData().put("pathId", request.getPathId());
        result.getData().put("payload", request.getPayload());
        result.getData().put("params", request.getParams());
        result.getWarnings().add("Generated v0 business handler executed. Replace with domain-specific persistence rules when smoke data is finalized.");
        return result;
    }
}
