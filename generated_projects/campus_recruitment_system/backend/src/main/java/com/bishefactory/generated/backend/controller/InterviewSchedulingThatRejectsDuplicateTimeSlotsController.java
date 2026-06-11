package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.InterviewSchedulingThatRejectsDuplicateTimeSlotsRequest;
import com.bishefactory.generated.backend.dto.InterviewSchedulingThatRejectsDuplicateTimeSlotsResult;
import com.bishefactory.generated.backend.service.InterviewSchedulingThatRejectsDuplicateTimeSlotsService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class InterviewSchedulingThatRejectsDuplicateTimeSlotsController {

    private final InterviewSchedulingThatRejectsDuplicateTimeSlotsService service;

    public InterviewSchedulingThatRejectsDuplicateTimeSlotsController(InterviewSchedulingThatRejectsDuplicateTimeSlotsService service) {
        this.service = service;
    }

    @PostMapping("/interviews/schedule")
    public Result<InterviewSchedulingThatRejectsDuplicateTimeSlotsResult> execute(
            @RequestBody(required = false) Map<String, Object> payload
    ) {
        InterviewSchedulingThatRejectsDuplicateTimeSlotsRequest request = new InterviewSchedulingThatRejectsDuplicateTimeSlotsRequest();
        request.setAction("interview-scheduling-that-rejects-duplicate-time-slots");
        request.setPayload(payload == null ? new LinkedHashMap<>() : payload);
        InterviewSchedulingThatRejectsDuplicateTimeSlotsResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
