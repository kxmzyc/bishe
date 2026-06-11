package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.RepairTicketWorkflowRequest;
import com.bishefactory.generated.backend.dto.RepairTicketWorkflowResult;
import com.bishefactory.generated.backend.service.RepairTicketWorkflowService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class RepairTicketWorkflowController {

    private final RepairTicketWorkflowService service;

    public RepairTicketWorkflowController(RepairTicketWorkflowService service) {
        this.service = service;
    }

    @PostMapping("/repair/{id}/process")
    public Result<RepairTicketWorkflowResult> execute(
            @PathVariable Long id,
            @RequestBody(required = false) Map<String, Object> payload
    ) {
        RepairTicketWorkflowRequest request = new RepairTicketWorkflowRequest();
        request.setAction("repair-ticket-workflow");
        request.setPathId(id);
        request.setPayload(payload == null ? new LinkedHashMap<>() : payload);
        RepairTicketWorkflowResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
