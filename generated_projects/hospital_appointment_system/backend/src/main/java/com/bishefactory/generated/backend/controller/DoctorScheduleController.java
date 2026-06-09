package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.DoctorSchedule;
import com.bishefactory.generated.backend.service.DoctorScheduleService;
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
@RequestMapping("/api/doctor-schedule")
public class DoctorScheduleController {

    private final DoctorScheduleService doctorScheduleService;

    public DoctorScheduleController(DoctorScheduleService doctorScheduleService) {
        this.doctorScheduleService = doctorScheduleService;
    }

    @GetMapping
    public Result<PageResult<DoctorSchedule>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<DoctorSchedule> page = doctorScheduleService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<DoctorSchedule> getById(@PathVariable Long id) {
        return Result.success(doctorScheduleService.getById(id));
    }

    @PostMapping
    public Result<DoctorSchedule> create(@RequestBody DoctorSchedule request) {
        doctorScheduleService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<DoctorSchedule> update(@PathVariable Long id, @RequestBody DoctorSchedule request) {
        request.setId(id);
        doctorScheduleService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        doctorScheduleService.removeById(id);
        return Result.success();
    }
}
