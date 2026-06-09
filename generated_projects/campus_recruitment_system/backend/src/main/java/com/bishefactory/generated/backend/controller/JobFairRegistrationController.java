package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.JobFairRegistration;
import com.bishefactory.generated.backend.service.JobFairRegistrationService;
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
@RequestMapping("/api/job-fair-registration")
public class JobFairRegistrationController {

    private final JobFairRegistrationService jobFairRegistrationService;

    public JobFairRegistrationController(JobFairRegistrationService jobFairRegistrationService) {
        this.jobFairRegistrationService = jobFairRegistrationService;
    }

    @GetMapping
    public Result<PageResult<JobFairRegistration>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<JobFairRegistration> page = jobFairRegistrationService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<JobFairRegistration> getById(@PathVariable Long id) {
        return Result.success(jobFairRegistrationService.getById(id));
    }

    @PostMapping
    public Result<JobFairRegistration> create(@RequestBody JobFairRegistration request) {
        jobFairRegistrationService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<JobFairRegistration> update(@PathVariable Long id, @RequestBody JobFairRegistration request) {
        request.setId(id);
        jobFairRegistrationService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        jobFairRegistrationService.removeById(id);
        return Result.success();
    }
}
