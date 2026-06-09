package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.UserFavorite;
import com.bishefactory.generated.backend.service.UserFavoriteService;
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
@RequestMapping("/api/user-favorite")
public class UserFavoriteController {

    private final UserFavoriteService userFavoriteService;

    public UserFavoriteController(UserFavoriteService userFavoriteService) {
        this.userFavoriteService = userFavoriteService;
    }

    @GetMapping
    public Result<PageResult<UserFavorite>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<UserFavorite> page = userFavoriteService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<UserFavorite> getById(@PathVariable Long id) {
        return Result.success(userFavoriteService.getById(id));
    }

    @PostMapping
    public Result<UserFavorite> create(@RequestBody UserFavorite request) {
        userFavoriteService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<UserFavorite> update(@PathVariable Long id, @RequestBody UserFavorite request) {
        request.setId(id);
        userFavoriteService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        userFavoriteService.removeById(id);
        return Result.success();
    }
}
