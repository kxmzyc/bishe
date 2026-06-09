package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.DormBuilding;
import com.bishefactory.generated.backend.service.DormBuildingService;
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
@RequestMapping("/api/dorm-building")
public class DormBuildingController {

    private final DormBuildingService dormBuildingService;

    public DormBuildingController(DormBuildingService dormBuildingService) {
        this.dormBuildingService = dormBuildingService;
    }

    @GetMapping
    public Result<PageResult<DormBuilding>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<DormBuilding> page = dormBuildingService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<DormBuilding> getById(@PathVariable Long id) {
        return Result.success(dormBuildingService.getById(id));
    }

    @PostMapping
    public Result<DormBuilding> create(@RequestBody DormBuilding request) {
        dormBuildingService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<DormBuilding> update(@PathVariable Long id, @RequestBody DormBuilding request) {
        request.setId(id);
        dormBuildingService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        dormBuildingService.removeById(id);
        return Result.success();
    }
}
