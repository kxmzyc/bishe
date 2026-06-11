package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.ClaimReviewStatesRequest;
import com.bishefactory.generated.backend.dto.ClaimReviewStatesResult;
import com.bishefactory.generated.backend.service.ClaimReviewStatesService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class ClaimReviewStatesController {

    private final ClaimReviewStatesService service;

    public ClaimReviewStatesController(ClaimReviewStatesService service) {
        this.service = service;
    }

    @PostMapping("/claim/{id}/review")
    public Result<ClaimReviewStatesResult> execute(
            @PathVariable Long id,
            @RequestBody(required = false) Map<String, Object> payload
    ) {
        ClaimReviewStatesRequest request = new ClaimReviewStatesRequest();
        request.setAction("claim-review-states");
        request.setPathId(id);
        request.setPayload(payload == null ? new LinkedHashMap<>() : payload);
        ClaimReviewStatesResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
