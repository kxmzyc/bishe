package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.AppointmentInventoryControlRequest;
import com.bishefactory.generated.backend.dto.AppointmentInventoryControlResult;
import com.bishefactory.generated.backend.service.AppointmentInventoryControlService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class AppointmentInventoryControlController {

    private final AppointmentInventoryControlService service;

    public AppointmentInventoryControlController(AppointmentInventoryControlService service) {
        this.service = service;
    }

    @PostMapping("/schedules")
    public Result<AppointmentInventoryControlResult> execute(
            @RequestBody(required = false) Map<String, Object> payload
    ) {
        AppointmentInventoryControlRequest request = new AppointmentInventoryControlRequest();
        request.setAction("appointment-inventory-control");
        request.setPayload(payload == null ? new LinkedHashMap<>() : payload);
        AppointmentInventoryControlResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
