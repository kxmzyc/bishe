package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.CampusLocationFiltersRequest;
import com.bishefactory.generated.backend.dto.CampusLocationFiltersResult;
import com.bishefactory.generated.backend.service.CampusLocationFiltersService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class CampusLocationFiltersController {

    private final CampusLocationFiltersService service;

    public CampusLocationFiltersController(CampusLocationFiltersService service) {
        this.service = service;
    }

    @GetMapping("/location/tree")
    public Result<CampusLocationFiltersResult> execute(
            @RequestParam Map<String, String> params
    ) {
        CampusLocationFiltersRequest request = new CampusLocationFiltersRequest();
        request.setAction("campus-location-filters");
        request.setParams(params);
        CampusLocationFiltersResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
