package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.dto.AppointmentInventoryControlResult;
import com.bishefactory.generated.backend.entity.Appointment;
import com.bishefactory.generated.backend.service.AppointmentService;
import java.util.LinkedHashMap;
import java.util.Map;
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
@RequestMapping("/api/appointment")
public class AppointmentController {

    private final AppointmentService appointmentService;

    public AppointmentController(AppointmentService appointmentService) {
        this.appointmentService = appointmentService;
    }

    @GetMapping
    public Result<PageResult<Appointment>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<Appointment> page = appointmentService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<Appointment> getById(@PathVariable Long id) {
        return Result.success(appointmentService.getById(id));
    }

    @PostMapping
    public Result<Appointment> create(@RequestBody Appointment request) {
        appointmentService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<Appointment> update(@PathVariable Long id, @RequestBody Appointment request) {
        request.setId(id);
        appointmentService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        appointmentService.removeById(id);
        return Result.success();
    }

    @PostMapping("/{id}/cancel")
    public Result<AppointmentInventoryControlResult> cancel(
            @PathVariable Long id,
            @RequestBody(required = false) Map<String, Object> payload
    ) {
        AppointmentInventoryControlResult result = appointmentService.cancelAppointment(
                id,
                payload == null ? new LinkedHashMap<>() : payload
        );
        if (!result.isAccepted()) {
            return Result.fail(String.join("; ", result.getErrors()));
        }
        return Result.success(result);
    }
}
