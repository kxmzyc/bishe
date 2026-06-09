package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.TradeOrder;
import com.bishefactory.generated.backend.service.TradeOrderService;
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
@RequestMapping("/api/trade-order")
public class TradeOrderController {

    private final TradeOrderService tradeOrderService;

    public TradeOrderController(TradeOrderService tradeOrderService) {
        this.tradeOrderService = tradeOrderService;
    }

    @GetMapping
    public Result<PageResult<TradeOrder>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<TradeOrder> page = tradeOrderService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<TradeOrder> getById(@PathVariable Long id) {
        return Result.success(tradeOrderService.getById(id));
    }

    @PostMapping
    public Result<TradeOrder> create(@RequestBody TradeOrder request) {
        tradeOrderService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<TradeOrder> update(@PathVariable Long id, @RequestBody TradeOrder request) {
        request.setId(id);
        tradeOrderService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        tradeOrderService.removeById(id);
        return Result.success();
    }
}
