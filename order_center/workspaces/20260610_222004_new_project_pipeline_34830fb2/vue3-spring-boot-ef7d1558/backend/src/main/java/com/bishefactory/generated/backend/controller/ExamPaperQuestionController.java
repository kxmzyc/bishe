package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.ExamPaperQuestion;
import com.bishefactory.generated.backend.service.ExamPaperQuestionService;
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
@RequestMapping("/api/exam-paper-question")
public class ExamPaperQuestionController {

    private final ExamPaperQuestionService examPaperQuestionService;

    public ExamPaperQuestionController(ExamPaperQuestionService examPaperQuestionService) {
        this.examPaperQuestionService = examPaperQuestionService;
    }

    @GetMapping
    public Result<PageResult<ExamPaperQuestion>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<ExamPaperQuestion> page = examPaperQuestionService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<ExamPaperQuestion> getById(@PathVariable Long id) {
        return Result.success(examPaperQuestionService.getById(id));
    }

    @PostMapping
    public Result<ExamPaperQuestion> create(@RequestBody ExamPaperQuestion request) {
        examPaperQuestionService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<ExamPaperQuestion> update(@PathVariable Long id, @RequestBody ExamPaperQuestion request) {
        request.setId(id);
        examPaperQuestionService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        examPaperQuestionService.removeById(id);
        return Result.success();
    }
}
