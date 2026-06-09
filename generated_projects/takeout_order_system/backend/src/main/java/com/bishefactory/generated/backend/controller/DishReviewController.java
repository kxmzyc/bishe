package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.DishReview;
import com.bishefactory.generated.backend.service.DishReviewService;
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
@RequestMapping("/api/dish-review")
public class DishReviewController {

    private final DishReviewService dishReviewService;

    public DishReviewController(DishReviewService dishReviewService) {
        this.dishReviewService = dishReviewService;
    }

    @GetMapping
    public Result<PageResult<DishReview>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<DishReview> page = dishReviewService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<DishReview> getById(@PathVariable Long id) {
        return Result.success(dishReviewService.getById(id));
    }

    @PostMapping
    public Result<DishReview> create(@RequestBody DishReview request) {
        dishReviewService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<DishReview> update(@PathVariable Long id, @RequestBody DishReview request) {
        request.setId(id);
        dishReviewService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        dishReviewService.removeById(id);
        return Result.success();
    }
}
