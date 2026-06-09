package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.OrderInfo;
import com.bishefactory.generated.backend.service.OrderInfoService;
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
@RequestMapping("/api/order-info")
public class OrderInfoController {

    private final OrderInfoService orderInfoService;

    public OrderInfoController(OrderInfoService orderInfoService) {
        this.orderInfoService = orderInfoService;
    }

    @GetMapping
    public Result<PageResult<OrderInfo>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<OrderInfo> page = orderInfoService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<OrderInfo> getById(@PathVariable Long id) {
        return Result.success(orderInfoService.getById(id));
    }

    @PostMapping
    public Result<OrderInfo> create(@RequestBody OrderInfo request) {
        orderInfoService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<OrderInfo> update(@PathVariable Long id, @RequestBody OrderInfo request) {
        request.setId(id);
        orderInfoService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        orderInfoService.removeById(id);
        return Result.success();
    }
}
