package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.PostFavorite;
import com.bishefactory.generated.backend.service.PostFavoriteService;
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
@RequestMapping("/api/post-favorite")
public class PostFavoriteController {

    private final PostFavoriteService postFavoriteService;

    public PostFavoriteController(PostFavoriteService postFavoriteService) {
        this.postFavoriteService = postFavoriteService;
    }

    @GetMapping
    public Result<PageResult<PostFavorite>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<PostFavorite> page = postFavoriteService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<PostFavorite> getById(@PathVariable Long id) {
        return Result.success(postFavoriteService.getById(id));
    }

    @PostMapping
    public Result<PostFavorite> create(@RequestBody PostFavorite request) {
        postFavoriteService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<PostFavorite> update(@PathVariable Long id, @RequestBody PostFavorite request) {
        request.setId(id);
        postFavoriteService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        postFavoriteService.removeById(id);
        return Result.success();
    }
}
