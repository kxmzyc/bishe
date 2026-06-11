package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.OrderStateMachineRequest;
import com.bishefactory.generated.backend.dto.OrderStateMachineResult;
import com.bishefactory.generated.backend.service.OrderStateMachineService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class OrderStateMachineController {

    private final OrderStateMachineService service;

    public OrderStateMachineController(OrderStateMachineService service) {
        this.service = service;
    }

    @PostMapping("/orders/checkout")
    public Result<OrderStateMachineResult> execute(
            @RequestBody(required = false) Map<String, Object> payload
    ) {
        OrderStateMachineRequest request = new OrderStateMachineRequest();
        request.setAction("order-state-machine");
        request.setPayload(payload == null ? new LinkedHashMap<>() : payload);
        OrderStateMachineResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
