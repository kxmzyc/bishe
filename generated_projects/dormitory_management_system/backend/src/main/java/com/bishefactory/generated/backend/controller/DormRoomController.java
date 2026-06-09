package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.DormRoom;
import com.bishefactory.generated.backend.service.DormRoomService;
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
@RequestMapping("/api/dorm-room")
public class DormRoomController {

    private final DormRoomService dormRoomService;

    public DormRoomController(DormRoomService dormRoomService) {
        this.dormRoomService = dormRoomService;
    }

    @GetMapping
    public Result<PageResult<DormRoom>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<DormRoom> page = dormRoomService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<DormRoom> getById(@PathVariable Long id) {
        return Result.success(dormRoomService.getById(id));
    }

    @PostMapping
    public Result<DormRoom> create(@RequestBody DormRoom request) {
        dormRoomService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<DormRoom> update(@PathVariable Long id, @RequestBody DormRoom request) {
        request.setId(id);
        dormRoomService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        dormRoomService.removeById(id);
        return Result.success();
    }
}
