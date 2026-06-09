package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.CommentLike;
import com.bishefactory.generated.backend.service.CommentLikeService;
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
@RequestMapping("/api/comment-like")
public class CommentLikeController {

    private final CommentLikeService commentLikeService;

    public CommentLikeController(CommentLikeService commentLikeService) {
        this.commentLikeService = commentLikeService;
    }

    @GetMapping
    public Result<PageResult<CommentLike>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<CommentLike> page = commentLikeService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<CommentLike> getById(@PathVariable Long id) {
        return Result.success(commentLikeService.getById(id));
    }

    @PostMapping
    public Result<CommentLike> create(@RequestBody CommentLike request) {
        commentLikeService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<CommentLike> update(@PathVariable Long id, @RequestBody CommentLike request) {
        request.setId(id);
        commentLikeService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        commentLikeService.removeById(id);
        return Result.success();
    }
}
