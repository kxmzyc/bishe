package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.MerchantDashboardRequest;
import com.bishefactory.generated.backend.dto.MerchantDashboardResult;
import com.bishefactory.generated.backend.service.MerchantDashboardService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class MerchantDashboardController {

    private final MerchantDashboardService service;

    public MerchantDashboardController(MerchantDashboardService service) {
        this.service = service;
    }

    @GetMapping("/stat/takeout-dashboard")
    public Result<MerchantDashboardResult> execute(
            @RequestParam Map<String, String> params
    ) {
        MerchantDashboardRequest request = new MerchantDashboardRequest();
        request.setAction("merchant-dashboard");
        request.setParams(params);
        MerchantDashboardResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
