package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.VisitorRecord;
import com.bishefactory.generated.backend.service.VisitorRecordService;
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
@RequestMapping("/api/visitor-record")
public class VisitorRecordController {

    private final VisitorRecordService visitorRecordService;

    public VisitorRecordController(VisitorRecordService visitorRecordService) {
        this.visitorRecordService = visitorRecordService;
    }

    @GetMapping
    public Result<PageResult<VisitorRecord>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<VisitorRecord> page = visitorRecordService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<VisitorRecord> getById(@PathVariable Long id) {
        return Result.success(visitorRecordService.getById(id));
    }

    @PostMapping
    public Result<VisitorRecord> create(@RequestBody VisitorRecord request) {
        visitorRecordService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<VisitorRecord> update(@PathVariable Long id, @RequestBody VisitorRecord request) {
        request.setId(id);
        visitorRecordService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        visitorRecordService.removeById(id);
        return Result.success();
    }
}
