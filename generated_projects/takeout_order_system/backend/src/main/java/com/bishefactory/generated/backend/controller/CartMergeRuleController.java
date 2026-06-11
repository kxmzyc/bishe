package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.CartMergeRuleRequest;
import com.bishefactory.generated.backend.dto.CartMergeRuleResult;
import com.bishefactory.generated.backend.service.CartMergeRuleService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class CartMergeRuleController {

    private final CartMergeRuleService service;

    public CartMergeRuleController(CartMergeRuleService service) {
        this.service = service;
    }

    @PostMapping("/cart/items")
    public Result<CartMergeRuleResult> execute(
            @RequestBody(required = false) Map<String, Object> payload
    ) {
        CartMergeRuleRequest request = new CartMergeRuleRequest();
        request.setAction("cart-merge-rule");
        request.setPayload(payload == null ? new LinkedHashMap<>() : payload);
        CartMergeRuleResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
