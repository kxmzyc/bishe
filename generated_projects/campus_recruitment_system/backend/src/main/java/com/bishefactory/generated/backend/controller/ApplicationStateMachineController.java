package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.ApplicationStateMachineRequest;
import com.bishefactory.generated.backend.dto.ApplicationStateMachineResult;
import com.bishefactory.generated.backend.service.ApplicationStateMachineService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class ApplicationStateMachineController {

    private final ApplicationStateMachineService service;

    public ApplicationStateMachineController(ApplicationStateMachineService service) {
        this.service = service;
    }

    @PostMapping("/applications")
    public Result<ApplicationStateMachineResult> execute(
            @RequestBody(required = false) Map<String, Object> payload
    ) {
        ApplicationStateMachineRequest request = new ApplicationStateMachineRequest();
        request.setAction("application-state-machine");
        request.setPayload(payload == null ? new LinkedHashMap<>() : payload);
        ApplicationStateMachineResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
