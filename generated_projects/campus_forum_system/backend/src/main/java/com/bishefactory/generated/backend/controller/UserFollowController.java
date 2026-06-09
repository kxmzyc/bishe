package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.UserFollow;
import com.bishefactory.generated.backend.service.UserFollowService;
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
@RequestMapping("/api/user-follow")
public class UserFollowController {

    private final UserFollowService userFollowService;

    public UserFollowController(UserFollowService userFollowService) {
        this.userFollowService = userFollowService;
    }

    @GetMapping
    public Result<PageResult<UserFollow>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<UserFollow> page = userFollowService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<UserFollow> getById(@PathVariable Long id) {
        return Result.success(userFollowService.getById(id));
    }

    @PostMapping
    public Result<UserFollow> create(@RequestBody UserFollow request) {
        userFollowService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<UserFollow> update(@PathVariable Long id, @RequestBody UserFollow request) {
        request.setId(id);
        userFollowService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        userFollowService.removeById(id);
        return Result.success();
    }
}
