package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.ForumCategory;
import com.bishefactory.generated.backend.service.ForumCategoryService;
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
@RequestMapping("/api/forum-category")
public class ForumCategoryController {

    private final ForumCategoryService forumCategoryService;

    public ForumCategoryController(ForumCategoryService forumCategoryService) {
        this.forumCategoryService = forumCategoryService;
    }

    @GetMapping
    public Result<PageResult<ForumCategory>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<ForumCategory> page = forumCategoryService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<ForumCategory> getById(@PathVariable Long id) {
        return Result.success(forumCategoryService.getById(id));
    }

    @PostMapping
    public Result<ForumCategory> create(@RequestBody ForumCategory request) {
        forumCategoryService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<ForumCategory> update(@PathVariable Long id, @RequestBody ForumCategory request) {
        request.setId(id);
        forumCategoryService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        forumCategoryService.removeById(id);
        return Result.success();
    }
}
