package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.ItemCategory;
import com.bishefactory.generated.backend.service.ItemCategoryService;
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
@RequestMapping("/api/item-category")
public class ItemCategoryController {

    private final ItemCategoryService itemCategoryService;

    public ItemCategoryController(ItemCategoryService itemCategoryService) {
        this.itemCategoryService = itemCategoryService;
    }

    @GetMapping
    public Result<PageResult<ItemCategory>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<ItemCategory> page = itemCategoryService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<ItemCategory> getById(@PathVariable Long id) {
        return Result.success(itemCategoryService.getById(id));
    }

    @PostMapping
    public Result<ItemCategory> create(@RequestBody ItemCategory request) {
        itemCategoryService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<ItemCategory> update(@PathVariable Long id, @RequestBody ItemCategory request) {
        request.setId(id);
        itemCategoryService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        itemCategoryService.removeById(id);
        return Result.success();
    }
}
