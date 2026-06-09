package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.ScheduleSlot;
import com.bishefactory.generated.backend.service.ScheduleSlotService;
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
@RequestMapping("/api/schedule-slot")
public class ScheduleSlotController {

    private final ScheduleSlotService scheduleSlotService;

    public ScheduleSlotController(ScheduleSlotService scheduleSlotService) {
        this.scheduleSlotService = scheduleSlotService;
    }

    @GetMapping
    public Result<PageResult<ScheduleSlot>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<ScheduleSlot> page = scheduleSlotService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<ScheduleSlot> getById(@PathVariable Long id) {
        return Result.success(scheduleSlotService.getById(id));
    }

    @PostMapping
    public Result<ScheduleSlot> create(@RequestBody ScheduleSlot request) {
        scheduleSlotService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<ScheduleSlot> update(@PathVariable Long id, @RequestBody ScheduleSlot request) {
        request.setId(id);
        scheduleSlotService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        scheduleSlotService.removeById(id);
        return Result.success();
    }
}
