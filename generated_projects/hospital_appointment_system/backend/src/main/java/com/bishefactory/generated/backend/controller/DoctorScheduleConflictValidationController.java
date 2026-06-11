package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.DoctorScheduleConflictValidationRequest;
import com.bishefactory.generated.backend.dto.DoctorScheduleConflictValidationResult;
import com.bishefactory.generated.backend.service.DoctorScheduleConflictValidationService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class DoctorScheduleConflictValidationController {

    private final DoctorScheduleConflictValidationService service;

    public DoctorScheduleConflictValidationController(DoctorScheduleConflictValidationService service) {
        this.service = service;
    }

    @GetMapping("/appointments/available")
    public Result<DoctorScheduleConflictValidationResult> execute(
            @RequestParam Map<String, String> params
    ) {
        DoctorScheduleConflictValidationRequest request = new DoctorScheduleConflictValidationRequest();
        request.setAction("doctor-schedule-conflict-validation");
        request.setParams(params);
        DoctorScheduleConflictValidationResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
