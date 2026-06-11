package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.LostFoundMatchingRequest;
import com.bishefactory.generated.backend.dto.LostFoundMatchingResult;
import com.bishefactory.generated.backend.service.LostFoundMatchingService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class LostFoundMatchingController {

    private final LostFoundMatchingService service;

    public LostFoundMatchingController(LostFoundMatchingService service) {
        this.service = service;
    }

    @PostMapping("/lost-found/publish")
    public Result<LostFoundMatchingResult> execute(
            @RequestBody(required = false) Map<String, Object> payload
    ) {
        LostFoundMatchingRequest request = new LostFoundMatchingRequest();
        request.setAction("lost-found-matching");
        request.setPayload(payload == null ? new LinkedHashMap<>() : payload);
        LostFoundMatchingResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
