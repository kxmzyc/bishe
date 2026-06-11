package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.GpaConversionRequest;
import com.bishefactory.generated.backend.dto.GpaConversionResult;
import com.bishefactory.generated.backend.service.GpaConversionService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class GpaConversionController {

    private final GpaConversionService service;

    public GpaConversionController(GpaConversionService service) {
        this.service = service;
    }

    @GetMapping("/stat/gpa")
    public Result<GpaConversionResult> execute(
            @RequestParam Map<String, String> params
    ) {
        GpaConversionRequest request = new GpaConversionRequest();
        request.setAction("gpa-conversion");
        request.setParams(params);
        GpaConversionResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
