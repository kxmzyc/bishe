package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.ItemComment;
import com.bishefactory.generated.backend.service.ItemCommentService;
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
@RequestMapping("/api/item-comment")
public class ItemCommentController {

    private final ItemCommentService itemCommentService;

    public ItemCommentController(ItemCommentService itemCommentService) {
        this.itemCommentService = itemCommentService;
    }

    @GetMapping
    public Result<PageResult<ItemComment>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<ItemComment> page = itemCommentService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<ItemComment> getById(@PathVariable Long id) {
        return Result.success(itemCommentService.getById(id));
    }

    @PostMapping
    public Result<ItemComment> create(@RequestBody ItemComment request) {
        itemCommentService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<ItemComment> update(@PathVariable Long id, @RequestBody ItemComment request) {
        request.setId(id);
        itemCommentService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        itemCommentService.removeById(id);
        return Result.success();
    }
}
