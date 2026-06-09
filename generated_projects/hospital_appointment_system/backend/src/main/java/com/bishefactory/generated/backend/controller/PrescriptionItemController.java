package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.PrescriptionItem;
import com.bishefactory.generated.backend.service.PrescriptionItemService;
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
@RequestMapping("/api/prescription-item")
public class PrescriptionItemController {

    private final PrescriptionItemService prescriptionItemService;

    public PrescriptionItemController(PrescriptionItemService prescriptionItemService) {
        this.prescriptionItemService = prescriptionItemService;
    }

    @GetMapping
    public Result<PageResult<PrescriptionItem>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<PrescriptionItem> page = prescriptionItemService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<PrescriptionItem> getById(@PathVariable Long id) {
        return Result.success(prescriptionItemService.getById(id));
    }

    @PostMapping
    public Result<PrescriptionItem> create(@RequestBody PrescriptionItem request) {
        prescriptionItemService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<PrescriptionItem> update(@PathVariable Long id, @RequestBody PrescriptionItem request) {
        request.setId(id);
        prescriptionItemService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        prescriptionItemService.removeById(id);
        return Result.success();
    }
}
