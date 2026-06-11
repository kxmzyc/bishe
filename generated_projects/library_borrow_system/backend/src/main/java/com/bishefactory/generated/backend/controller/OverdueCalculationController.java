package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.OverdueCalculationRequest;
import com.bishefactory.generated.backend.dto.OverdueCalculationResult;
import com.bishefactory.generated.backend.service.OverdueCalculationService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class OverdueCalculationController {

    private final OverdueCalculationService service;

    public OverdueCalculationController(OverdueCalculationService service) {
        this.service = service;
    }

    @PostMapping("/borrow/{id}/renew")
    public Result<OverdueCalculationResult> execute(
            @PathVariable Long id,
            @RequestBody(required = false) Map<String, Object> payload
    ) {
        OverdueCalculationRequest request = new OverdueCalculationRequest();
        request.setAction("overdue-calculation");
        request.setPathId(id);
        request.setPayload(payload == null ? new LinkedHashMap<>() : payload);
        OverdueCalculationResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
