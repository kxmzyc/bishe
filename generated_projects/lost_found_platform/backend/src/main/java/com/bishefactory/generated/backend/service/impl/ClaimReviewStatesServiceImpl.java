package com.bishefactory.generated.backend.service.impl;

import com.bishefactory.generated.backend.dto.ClaimReviewStatesRequest;
import com.bishefactory.generated.backend.dto.ClaimReviewStatesResult;
import com.bishefactory.generated.backend.service.ClaimReviewStatesService;
import java.time.LocalDateTime;
import org.springframework.stereotype.Service;

@Service
public class ClaimReviewStatesServiceImpl implements ClaimReviewStatesService {

    @Override
    public ClaimReviewStatesResult execute(ClaimReviewStatesRequest request) {
        ClaimReviewStatesResult result = new ClaimReviewStatesResult();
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
