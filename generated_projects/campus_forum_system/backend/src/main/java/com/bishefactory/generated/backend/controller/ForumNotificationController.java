package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.ForumNotification;
import com.bishefactory.generated.backend.service.ForumNotificationService;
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
@RequestMapping("/api/forum-notification")
public class ForumNotificationController {

    private final ForumNotificationService forumNotificationService;

    public ForumNotificationController(ForumNotificationService forumNotificationService) {
        this.forumNotificationService = forumNotificationService;
    }

    @GetMapping
    public Result<PageResult<ForumNotification>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<ForumNotification> page = forumNotificationService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<ForumNotification> getById(@PathVariable Long id) {
        return Result.success(forumNotificationService.getById(id));
    }

    @PostMapping
    public Result<ForumNotification> create(@RequestBody ForumNotification request) {
        forumNotificationService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<ForumNotification> update(@PathVariable Long id, @RequestBody ForumNotification request) {
        request.setId(id);
        forumNotificationService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        forumNotificationService.removeById(id);
        return Result.success();
    }
}
