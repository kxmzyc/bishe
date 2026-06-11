package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.ComposeExamPaperRequest;
import com.bishefactory.generated.backend.dto.ComposeExamPaperResult;
import com.bishefactory.generated.backend.entity.ExamPaper;
import com.bishefactory.generated.backend.service.ExamPaperService;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/exam-paper")
public class ExamPaperController {

    private final ExamPaperService examPaperService;

    public ExamPaperController(ExamPaperService examPaperService) {
        this.examPaperService = examPaperService;
    }

    @GetMapping
    public Result<PageResult<ExamPaper>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<ExamPaper> page = examPaperService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<ExamPaper> getById(@PathVariable Long id) {
        return Result.success(examPaperService.getById(id));
    }

    @PostMapping
    public Result<ExamPaper> create(@RequestBody ExamPaper request) {
        examPaperService.save(request);
        return Result.success(request);
    }

    @PostMapping("/compose")
    public Result<ComposeExamPaperResult> compose(@RequestBody ComposeExamPaperRequest request) {
        ComposeExamPaperResult result = examPaperService.compose(request);
        if (!result.isValid()) {
            return Result.fail(String.join("; ", result.getErrors()), result);
        }
        return Result.success(result);
    }

    @PutMapping("/{id}")
    public Result<ExamPaper> update(@PathVariable Long id, @RequestBody ExamPaper request) {
        request.setId(id);
        examPaperService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        examPaperService.removeById(id);
        return Result.success();
    }
}
