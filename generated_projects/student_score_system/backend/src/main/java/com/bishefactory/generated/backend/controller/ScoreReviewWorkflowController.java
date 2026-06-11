package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.ScoreReviewWorkflowRequest;
import com.bishefactory.generated.backend.dto.ScoreReviewWorkflowResult;
import com.bishefactory.generated.backend.service.ScoreReviewWorkflowService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class ScoreReviewWorkflowController {

    private final ScoreReviewWorkflowService service;

    public ScoreReviewWorkflowController(ScoreReviewWorkflowService service) {
        this.service = service;
    }

    @GetMapping("/stat/score-warning/score-review-workflow")
    public Result<ScoreReviewWorkflowResult> execute(
            @RequestParam Map<String, String> params
    ) {
        ScoreReviewWorkflowRequest request = new ScoreReviewWorkflowRequest();
        request.setAction("score-review-workflow");
        request.setParams(params);
        ScoreReviewWorkflowResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
