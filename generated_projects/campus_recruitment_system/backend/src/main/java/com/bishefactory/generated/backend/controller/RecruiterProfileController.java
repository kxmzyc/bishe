package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.RecruiterProfile;
import com.bishefactory.generated.backend.service.RecruiterProfileService;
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
@RequestMapping("/api/recruiter-profile")
public class RecruiterProfileController {

    private final RecruiterProfileService recruiterProfileService;

    public RecruiterProfileController(RecruiterProfileService recruiterProfileService) {
        this.recruiterProfileService = recruiterProfileService;
    }

    @GetMapping
    public Result<PageResult<RecruiterProfile>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<RecruiterProfile> page = recruiterProfileService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<RecruiterProfile> getById(@PathVariable Long id) {
        return Result.success(recruiterProfileService.getById(id));
    }

    @PostMapping
    public Result<RecruiterProfile> create(@RequestBody RecruiterProfile request) {
        recruiterProfileService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<RecruiterProfile> update(@PathVariable Long id, @RequestBody RecruiterProfile request) {
        request.setId(id);
        recruiterProfileService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        recruiterProfileService.removeById(id);
        return Result.success();
    }
}
