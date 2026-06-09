package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.AccommodationRecord;
import com.bishefactory.generated.backend.service.AccommodationRecordService;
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
@RequestMapping("/api/accommodation-record")
public class AccommodationRecordController {

    private final AccommodationRecordService accommodationRecordService;

    public AccommodationRecordController(AccommodationRecordService accommodationRecordService) {
        this.accommodationRecordService = accommodationRecordService;
    }

    @GetMapping
    public Result<PageResult<AccommodationRecord>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<AccommodationRecord> page = accommodationRecordService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<AccommodationRecord> getById(@PathVariable Long id) {
        return Result.success(accommodationRecordService.getById(id));
    }

    @PostMapping
    public Result<AccommodationRecord> create(@RequestBody AccommodationRecord request) {
        accommodationRecordService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<AccommodationRecord> update(@PathVariable Long id, @RequestBody AccommodationRecord request) {
        request.setId(id);
        accommodationRecordService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        accommodationRecordService.removeById(id);
        return Result.success();
    }
}
