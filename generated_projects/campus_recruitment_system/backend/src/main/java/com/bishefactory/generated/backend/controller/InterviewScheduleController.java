package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.InterviewSchedule;
import com.bishefactory.generated.backend.service.InterviewScheduleService;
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
@RequestMapping("/api/interview-schedule")
public class InterviewScheduleController {

    private final InterviewScheduleService interviewScheduleService;

    public InterviewScheduleController(InterviewScheduleService interviewScheduleService) {
        this.interviewScheduleService = interviewScheduleService;
    }

    @GetMapping
    public Result<PageResult<InterviewSchedule>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<InterviewSchedule> page = interviewScheduleService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<InterviewSchedule> getById(@PathVariable Long id) {
        return Result.success(interviewScheduleService.getById(id));
    }

    @PostMapping
    public Result<InterviewSchedule> create(@RequestBody InterviewSchedule request) {
        interviewScheduleService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<InterviewSchedule> update(@PathVariable Long id, @RequestBody InterviewSchedule request) {
        request.setId(id);
        interviewScheduleService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        interviewScheduleService.removeById(id);
        return Result.success();
    }
}
