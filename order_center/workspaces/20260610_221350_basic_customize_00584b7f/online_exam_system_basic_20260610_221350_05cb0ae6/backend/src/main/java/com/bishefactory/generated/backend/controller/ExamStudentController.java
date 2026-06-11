package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.ExamStudent;
import com.bishefactory.generated.backend.service.ExamStudentService;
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
@RequestMapping("/api/exam-student")
public class ExamStudentController {

    private final ExamStudentService examStudentService;

    public ExamStudentController(ExamStudentService examStudentService) {
        this.examStudentService = examStudentService;
    }

    @GetMapping
    public Result<PageResult<ExamStudent>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<ExamStudent> page = examStudentService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<ExamStudent> getById(@PathVariable Long id) {
        return Result.success(examStudentService.getById(id));
    }

    @PostMapping
    public Result<ExamStudent> create(@RequestBody ExamStudent request) {
        examStudentService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<ExamStudent> update(@PathVariable Long id, @RequestBody ExamStudent request) {
        request.setId(id);
        examStudentService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        examStudentService.removeById(id);
        return Result.success();
    }
}
