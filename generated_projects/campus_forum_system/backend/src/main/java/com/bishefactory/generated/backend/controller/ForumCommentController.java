package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.ForumComment;
import com.bishefactory.generated.backend.service.ForumCommentService;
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
@RequestMapping("/api/forum-comment")
public class ForumCommentController {

    private final ForumCommentService forumCommentService;

    public ForumCommentController(ForumCommentService forumCommentService) {
        this.forumCommentService = forumCommentService;
    }

    @GetMapping
    public Result<PageResult<ForumComment>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<ForumComment> page = forumCommentService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<ForumComment> getById(@PathVariable Long id) {
        return Result.success(forumCommentService.getById(id));
    }

    @PostMapping
    public Result<ForumComment> create(@RequestBody ForumComment request) {
        forumCommentService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<ForumComment> update(@PathVariable Long id, @RequestBody ForumComment request) {
        request.setId(id);
        forumCommentService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        forumCommentService.removeById(id);
        return Result.success();
    }
}
