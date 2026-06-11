package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.HygieneScoreRankingRequest;
import com.bishefactory.generated.backend.dto.HygieneScoreRankingResult;
import com.bishefactory.generated.backend.service.HygieneScoreRankingService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class HygieneScoreRankingController {

    private final HygieneScoreRankingService service;

    public HygieneScoreRankingController(HygieneScoreRankingService service) {
        this.service = service;
    }

    @GetMapping("/stat/dorm-score")
    public Result<HygieneScoreRankingResult> execute(
            @RequestParam Map<String, String> params
    ) {
        HygieneScoreRankingRequest request = new HygieneScoreRankingRequest();
        request.setAction("hygiene-score-ranking");
        request.setParams(params);
        HygieneScoreRankingResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
