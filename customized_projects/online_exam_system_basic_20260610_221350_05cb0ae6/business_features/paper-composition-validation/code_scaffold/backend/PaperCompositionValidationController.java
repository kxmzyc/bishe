package com.bishefactory.generated.backend.business;

import com.bishefactory.generated.backend.common.Result;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;

/**
 * Controller skeleton for Paper composition validation for duplicate questions, question type quota, total score, and subject consistency..
 */
@RestController
@RequestMapping("/api/exam-paper")
public class PaperCompositionValidationController {

    private final PaperCompositionValidationService service;

    public PaperCompositionValidationController(PaperCompositionValidationService service) {
        this.service = service;
    }

    @PostMapping("/compose")
    public Result<PaperCompositionValidationResult> execute(@RequestBody PaperCompositionValidationRequest request) {
        return Result.success(service.execute(request));
    }
}
