package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.ForumReport;
import com.bishefactory.generated.backend.service.ForumReportService;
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
@RequestMapping("/api/forum-report")
public class ForumReportController {

    private final ForumReportService forumReportService;

    public ForumReportController(ForumReportService forumReportService) {
        this.forumReportService = forumReportService;
    }

    @GetMapping
    public Result<PageResult<ForumReport>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<ForumReport> page = forumReportService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<ForumReport> getById(@PathVariable Long id) {
        return Result.success(forumReportService.getById(id));
    }

    @PostMapping
    public Result<ForumReport> create(@RequestBody ForumReport request) {
        forumReportService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<ForumReport> update(@PathVariable Long id, @RequestBody ForumReport request) {
        request.setId(id);
        forumReportService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        forumReportService.removeById(id);
        return Result.success();
    }
}
