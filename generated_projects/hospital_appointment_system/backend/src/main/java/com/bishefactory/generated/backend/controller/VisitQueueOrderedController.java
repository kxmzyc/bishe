package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.VisitQueueOrderedRequest;
import com.bishefactory.generated.backend.dto.VisitQueueOrderedResult;
import com.bishefactory.generated.backend.service.VisitQueueOrderedService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class VisitQueueOrderedController {

    private final VisitQueueOrderedService service;

    public VisitQueueOrderedController(VisitQueueOrderedService service) {
        this.service = service;
    }

    @PostMapping("/appointments/{id}/check-in")
    public Result<VisitQueueOrderedResult> execute(
            @PathVariable Long id,
            @RequestBody(required = false) Map<String, Object> payload
    ) {
        VisitQueueOrderedRequest request = new VisitQueueOrderedRequest();
        request.setAction("visit-queue-ordered");
        request.setPathId(id);
        request.setPayload(payload == null ? new LinkedHashMap<>() : payload);
        VisitQueueOrderedResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
