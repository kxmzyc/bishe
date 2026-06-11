package com.bishefactory.generated.backend.service.impl;

import com.bishefactory.generated.backend.dto.BedAllocationRuleRequest;
import com.bishefactory.generated.backend.dto.BedAllocationRuleResult;
import com.bishefactory.generated.backend.service.BedAllocationRuleService;
import java.time.LocalDateTime;
import org.springframework.stereotype.Service;

@Service
public class BedAllocationRuleServiceImpl implements BedAllocationRuleService {

    @Override
    public BedAllocationRuleResult execute(BedAllocationRuleRequest request) {
        BedAllocationRuleResult result = new BedAllocationRuleResult();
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
