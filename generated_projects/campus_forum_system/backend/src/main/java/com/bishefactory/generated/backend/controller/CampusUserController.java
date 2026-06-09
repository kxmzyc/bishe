package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.CampusUser;
import com.bishefactory.generated.backend.service.CampusUserService;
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
@RequestMapping("/api/campus-user")
public class CampusUserController {

    private final CampusUserService campusUserService;

    public CampusUserController(CampusUserService campusUserService) {
        this.campusUserService = campusUserService;
    }

    @GetMapping
    public Result<PageResult<CampusUser>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<CampusUser> page = campusUserService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<CampusUser> getById(@PathVariable Long id) {
        return Result.success(campusUserService.getById(id));
    }

    @PostMapping
    public Result<CampusUser> create(@RequestBody CampusUser request) {
        campusUserService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<CampusUser> update(@PathVariable Long id, @RequestBody CampusUser request) {
        request.setId(id);
        campusUserService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        campusUserService.removeById(id);
        return Result.success();
    }
}
