package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.TeachingTask;
import com.bishefactory.generated.backend.service.TeachingTaskService;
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
@RequestMapping("/api/teaching-task")
public class TeachingTaskController {

    private final TeachingTaskService teachingTaskService;

    public TeachingTaskController(TeachingTaskService teachingTaskService) {
        this.teachingTaskService = teachingTaskService;
    }

    @GetMapping
    public Result<PageResult<TeachingTask>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<TeachingTask> page = teachingTaskService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<TeachingTask> getById(@PathVariable Long id) {
        return Result.success(teachingTaskService.getById(id));
    }

    @PostMapping
    public Result<TeachingTask> create(@RequestBody TeachingTask request) {
        teachingTaskService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<TeachingTask> update(@PathVariable Long id, @RequestBody TeachingTask request) {
        request.setId(id);
        teachingTaskService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        teachingTaskService.removeById(id);
        return Result.success();
    }
}
