package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.DeliveryRecord;
import com.bishefactory.generated.backend.service.DeliveryRecordService;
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
@RequestMapping("/api/delivery-record")
public class DeliveryRecordController {

    private final DeliveryRecordService deliveryRecordService;

    public DeliveryRecordController(DeliveryRecordService deliveryRecordService) {
        this.deliveryRecordService = deliveryRecordService;
    }

    @GetMapping
    public Result<PageResult<DeliveryRecord>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<DeliveryRecord> page = deliveryRecordService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<DeliveryRecord> getById(@PathVariable Long id) {
        return Result.success(deliveryRecordService.getById(id));
    }

    @PostMapping
    public Result<DeliveryRecord> create(@RequestBody DeliveryRecord request) {
        deliveryRecordService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<DeliveryRecord> update(@PathVariable Long id, @RequestBody DeliveryRecord request) {
        request.setId(id);
        deliveryRecordService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        deliveryRecordService.removeById(id);
        return Result.success();
    }
}
