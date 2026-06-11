package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.BedAllocationRuleRequest;
import com.bishefactory.generated.backend.dto.BedAllocationRuleResult;
import com.bishefactory.generated.backend.service.BedAllocationRuleService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class BedAllocationRuleController {

    private final BedAllocationRuleService service;

    public BedAllocationRuleController(BedAllocationRuleService service) {
        this.service = service;
    }

    @PostMapping("/dorm/assign-bed")
    public Result<BedAllocationRuleResult> execute(
            @RequestBody(required = false) Map<String, Object> payload
    ) {
        BedAllocationRuleRequest request = new BedAllocationRuleRequest();
        request.setAction("bed-allocation-rule");
        request.setPayload(payload == null ? new LinkedHashMap<>() : payload);
        BedAllocationRuleResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
