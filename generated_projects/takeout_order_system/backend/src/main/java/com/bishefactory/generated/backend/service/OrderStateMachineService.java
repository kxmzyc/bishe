package com.bishefactory.generated.backend.service;

import com.bishefactory.generated.backend.dto.OrderStateMachineRequest;
import com.bishefactory.generated.backend.dto.OrderStateMachineResult;

public interface OrderStateMachineService {
    OrderStateMachineResult execute(OrderStateMachineRequest request);
}
