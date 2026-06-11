package com.bishefactory.generated.backend.service;

import com.bishefactory.generated.backend.dto.OverdueCalculationRequest;
import com.bishefactory.generated.backend.dto.OverdueCalculationResult;

public interface OverdueCalculationService {
    OverdueCalculationResult execute(OverdueCalculationRequest request);
}
