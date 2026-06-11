package com.bishefactory.generated.backend.service;

import com.bishefactory.generated.backend.dto.BedAllocationRuleRequest;
import com.bishefactory.generated.backend.dto.BedAllocationRuleResult;

public interface BedAllocationRuleService {
    BedAllocationRuleResult execute(BedAllocationRuleRequest request);
}
