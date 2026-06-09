package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.ClaimApplication;
import com.bishefactory.generated.backend.service.ClaimApplicationService;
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
@RequestMapping("/api/claim-application")
public class ClaimApplicationController {

    private final ClaimApplicationService claimApplicationService;

    public ClaimApplicationController(ClaimApplicationService claimApplicationService) {
        this.claimApplicationService = claimApplicationService;
    }

    @GetMapping
    public Result<PageResult<ClaimApplication>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<ClaimApplication> page = claimApplicationService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<ClaimApplication> getById(@PathVariable Long id) {
        return Result.success(claimApplicationService.getById(id));
    }

    @PostMapping
    public Result<ClaimApplication> create(@RequestBody ClaimApplication request) {
        claimApplicationService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<ClaimApplication> update(@PathVariable Long id, @RequestBody ClaimApplication request) {
        request.setId(id);
        claimApplicationService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        claimApplicationService.removeById(id);
        return Result.success();
    }
}
