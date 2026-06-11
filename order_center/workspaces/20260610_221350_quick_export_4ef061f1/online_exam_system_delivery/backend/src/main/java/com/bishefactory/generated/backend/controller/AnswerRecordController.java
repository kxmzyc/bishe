package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.AnswerRecord;
import com.bishefactory.generated.backend.service.AnswerRecordService;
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
@RequestMapping("/api/answer-record")
public class AnswerRecordController {

    private final AnswerRecordService answerRecordService;

    public AnswerRecordController(AnswerRecordService answerRecordService) {
        this.answerRecordService = answerRecordService;
    }

    @GetMapping
    public Result<PageResult<AnswerRecord>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<AnswerRecord> page = answerRecordService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<AnswerRecord> getById(@PathVariable Long id) {
        return Result.success(answerRecordService.getById(id));
    }

    @PostMapping
    public Result<AnswerRecord> create(@RequestBody AnswerRecord request) {
        answerRecordService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<AnswerRecord> update(@PathVariable Long id, @RequestBody AnswerRecord request) {
        request.setId(id);
        answerRecordService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        answerRecordService.removeById(id);
        return Result.success();
    }
}
