package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.BargainingWorkflowRequest;
import com.bishefactory.generated.backend.dto.BargainingWorkflowResult;
import com.bishefactory.generated.backend.service.BargainingWorkflowService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class BargainingWorkflowController {

    private final BargainingWorkflowService service;

    public BargainingWorkflowController(BargainingWorkflowService service) {
        this.service = service;
    }

    @PostMapping("/books/{id}/offer")
    public Result<BargainingWorkflowResult> execute(
            @PathVariable Long id,
            @RequestBody(required = false) Map<String, Object> payload
    ) {
        BargainingWorkflowRequest request = new BargainingWorkflowRequest();
        request.setAction("bargaining-workflow");
        request.setPathId(id);
        request.setPayload(payload == null ? new LinkedHashMap<>() : payload);
        BargainingWorkflowResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
