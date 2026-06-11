package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.AcademicWarningRequest;
import com.bishefactory.generated.backend.dto.AcademicWarningResult;
import com.bishefactory.generated.backend.service.AcademicWarningService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class AcademicWarningController {

    private final AcademicWarningService service;

    public AcademicWarningController(AcademicWarningService service) {
        this.service = service;
    }

    @GetMapping("/stat/score-warning")
    public Result<AcademicWarningResult> execute(
            @RequestParam Map<String, String> params
    ) {
        AcademicWarningRequest request = new AcademicWarningRequest();
        request.setAction("academic-warning");
        request.setParams(params);
        AcademicWarningResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
