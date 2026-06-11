package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.BorrowingRuleValidationRequest;
import com.bishefactory.generated.backend.dto.BorrowingRuleValidationResult;
import com.bishefactory.generated.backend.service.BorrowingRuleValidationService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class BorrowingRuleValidationController {

    private final BorrowingRuleValidationService service;

    public BorrowingRuleValidationController(BorrowingRuleValidationService service) {
        this.service = service;
    }

    @PostMapping("/borrow/checkout")
    public Result<BorrowingRuleValidationResult> execute(
            @RequestBody(required = false) Map<String, Object> payload
    ) {
        BorrowingRuleValidationRequest request = new BorrowingRuleValidationRequest();
        request.setAction("borrowing-rule-validation");
        request.setPayload(payload == null ? new LinkedHashMap<>() : payload);
        BorrowingRuleValidationResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
