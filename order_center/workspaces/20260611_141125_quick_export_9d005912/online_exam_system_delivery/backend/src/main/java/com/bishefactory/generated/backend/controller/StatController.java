package com.bishefactory.generated.backend.controller;

import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.ExamScoreStatResult;
import com.bishefactory.generated.backend.service.ScoreStatService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/stat")
public class StatController {

    private final ScoreStatService scoreStatService;

    public StatController(ScoreStatService scoreStatService) {
        this.scoreStatService = scoreStatService;
    }

    @GetMapping("/exam-score")
    public Result<ExamScoreStatResult> examScore(@RequestParam(required = false) Long examId) {
        return Result.success(scoreStatService.examScore(examId));
    }
}
