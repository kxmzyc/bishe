package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.QuestionOption;
import com.bishefactory.generated.backend.service.QuestionOptionService;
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
@RequestMapping("/api/question-option")
public class QuestionOptionController {

    private final QuestionOptionService questionOptionService;

    public QuestionOptionController(QuestionOptionService questionOptionService) {
        this.questionOptionService = questionOptionService;
    }

    @GetMapping
    public Result<PageResult<QuestionOption>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<QuestionOption> page = questionOptionService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<QuestionOption> getById(@PathVariable Long id) {
        return Result.success(questionOptionService.getById(id));
    }

    @PostMapping
    public Result<QuestionOption> create(@RequestBody QuestionOption request) {
        questionOptionService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<QuestionOption> update(@PathVariable Long id, @RequestBody QuestionOption request) {
        request.setId(id);
        questionOptionService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        questionOptionService.removeById(id);
        return Result.success();
    }
}
