package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.MessageNotice;
import com.bishefactory.generated.backend.service.MessageNoticeService;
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
@RequestMapping("/api/message-notice")
public class MessageNoticeController {

    private final MessageNoticeService messageNoticeService;

    public MessageNoticeController(MessageNoticeService messageNoticeService) {
        this.messageNoticeService = messageNoticeService;
    }

    @GetMapping
    public Result<PageResult<MessageNotice>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<MessageNotice> page = messageNoticeService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<MessageNotice> getById(@PathVariable Long id) {
        return Result.success(messageNoticeService.getById(id));
    }

    @PostMapping
    public Result<MessageNotice> create(@RequestBody MessageNotice request) {
        messageNoticeService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<MessageNotice> update(@PathVariable Long id, @RequestBody MessageNotice request) {
        request.setId(id);
        messageNoticeService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        messageNoticeService.removeById(id);
        return Result.success();
    }
}
