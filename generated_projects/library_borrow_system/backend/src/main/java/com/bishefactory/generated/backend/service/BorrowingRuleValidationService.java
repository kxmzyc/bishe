package com.bishefactory.generated.backend.service;

import com.bishefactory.generated.backend.dto.BorrowingRuleValidationRequest;
import com.bishefactory.generated.backend.dto.BorrowingRuleValidationResult;

public interface BorrowingRuleValidationService {
    BorrowingRuleValidationResult execute(BorrowingRuleValidationRequest request);
}
