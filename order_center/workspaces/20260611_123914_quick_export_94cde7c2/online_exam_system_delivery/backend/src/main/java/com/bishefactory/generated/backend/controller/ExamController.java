package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.PublishExamRequest;
import com.bishefactory.generated.backend.dto.PublishExamResult;
import com.bishefactory.generated.backend.entity.Exam;
import com.bishefactory.generated.backend.service.ExamService;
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
@RequestMapping("/api/exam")
public class ExamController {

    private final ExamService examService;

    public ExamController(ExamService examService) {
        this.examService = examService;
    }

    @GetMapping
    public Result<PageResult<Exam>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<Exam> page = examService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<Exam> getById(@PathVariable Long id) {
        return Result.success(examService.getById(id));
    }

    @PostMapping
    public Result<Exam> create(@RequestBody Exam request) {
        examService.save(request);
        return Result.success(request);
    }

    @PostMapping("/publish")
    public Result<PublishExamResult> publish(@RequestBody PublishExamRequest request) {
        PublishExamResult result = examService.publish(request);
        if (!result.isValid()) {
            return Result.fail(String.join("; ", result.getErrors()), result);
        }
        return Result.success(result);
    }

    @PutMapping("/{id}")
    public Result<Exam> update(@PathVariable Long id, @RequestBody Exam request) {
        request.setId(id);
        examService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        examService.removeById(id);
        return Result.success();
    }
}
