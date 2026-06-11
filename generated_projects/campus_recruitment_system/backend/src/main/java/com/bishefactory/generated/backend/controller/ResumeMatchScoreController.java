package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.ResumeMatchScoreRequest;
import com.bishefactory.generated.backend.dto.ResumeMatchScoreResult;
import com.bishefactory.generated.backend.service.ResumeMatchScoreService;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class ResumeMatchScoreController {

    private final ResumeMatchScoreService service;

    public ResumeMatchScoreController(ResumeMatchScoreService service) {
        this.service = service;
    }

    @GetMapping("/jobs/{id}/matches")
    public Result<ResumeMatchScoreResult> execute(
            @PathVariable Long id,
            @RequestParam Map<String, String> params
    ) {
        ResumeMatchScoreRequest request = new ResumeMatchScoreRequest();
        request.setAction("resume-match-score");
        request.setPathId(id);
        request.setParams(params);
        ResumeMatchScoreResult result = service.execute(request);
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
