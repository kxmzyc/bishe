package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.NotificationMessage;
import com.bishefactory.generated.backend.service.NotificationMessageService;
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
@RequestMapping("/api/notification-message")
public class NotificationMessageController {

    private final NotificationMessageService notificationMessageService;

    public NotificationMessageController(NotificationMessageService notificationMessageService) {
        this.notificationMessageService = notificationMessageService;
    }

    @GetMapping
    public Result<PageResult<NotificationMessage>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<NotificationMessage> page = notificationMessageService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<NotificationMessage> getById(@PathVariable Long id) {
        return Result.success(notificationMessageService.getById(id));
    }

    @PostMapping
    public Result<NotificationMessage> create(@RequestBody NotificationMessage request) {
        notificationMessageService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<NotificationMessage> update(@PathVariable Long id, @RequestBody NotificationMessage request) {
        request.setId(id);
        notificationMessageService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        notificationMessageService.removeById(id);
        return Result.success();
    }
}
