package com.bishefactory.generated.backend.service;

import com.bishefactory.generated.backend.dto.ApplicationStateMachineRequest;
import com.bishefactory.generated.backend.dto.ApplicationStateMachineResult;

public interface ApplicationStateMachineService {
    ApplicationStateMachineResult execute(ApplicationStateMachineRequest request);
}
