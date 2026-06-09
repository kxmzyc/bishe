package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.CampusLocation;
import com.bishefactory.generated.backend.service.CampusLocationService;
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
@RequestMapping("/api/campus-location")
public class CampusLocationController {

    private final CampusLocationService campusLocationService;

    public CampusLocationController(CampusLocationService campusLocationService) {
        this.campusLocationService = campusLocationService;
    }

    @GetMapping
    public Result<PageResult<CampusLocation>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<CampusLocation> page = campusLocationService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<CampusLocation> getById(@PathVariable Long id) {
        return Result.success(campusLocationService.getById(id));
    }

    @PostMapping
    public Result<CampusLocation> create(@RequestBody CampusLocation request) {
        campusLocationService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<CampusLocation> update(@PathVariable Long id, @RequestBody CampusLocation request) {
        request.setId(id);
        campusLocationService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        campusLocationService.removeById(id);
        return Result.success();
    }
}
