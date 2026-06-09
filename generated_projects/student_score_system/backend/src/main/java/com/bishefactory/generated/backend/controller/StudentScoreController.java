package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.StudentScore;
import com.bishefactory.generated.backend.service.StudentScoreService;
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
@RequestMapping("/api/student-score")
public class StudentScoreController {

    private final StudentScoreService studentScoreService;

    public StudentScoreController(StudentScoreService studentScoreService) {
        this.studentScoreService = studentScoreService;
    }

    @GetMapping
    public Result<PageResult<StudentScore>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<StudentScore> page = studentScoreService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<StudentScore> getById(@PathVariable Long id) {
        return Result.success(studentScoreService.getById(id));
    }

    @PostMapping
    public Result<StudentScore> create(@RequestBody StudentScore request) {
        studentScoreService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<StudentScore> update(@PathVariable Long id, @RequestBody StudentScore request) {
        request.setId(id);
        studentScoreService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        studentScoreService.removeById(id);
        return Result.success();
    }
}
