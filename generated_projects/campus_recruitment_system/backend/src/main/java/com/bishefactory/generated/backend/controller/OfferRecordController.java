package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.OfferRecord;
import com.bishefactory.generated.backend.service.OfferRecordService;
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
@RequestMapping("/api/offer-record")
public class OfferRecordController {

    private final OfferRecordService offerRecordService;

    public OfferRecordController(OfferRecordService offerRecordService) {
        this.offerRecordService = offerRecordService;
    }

    @GetMapping
    public Result<PageResult<OfferRecord>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<OfferRecord> page = offerRecordService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<OfferRecord> getById(@PathVariable Long id) {
        return Result.success(offerRecordService.getById(id));
    }

    @PostMapping
    public Result<OfferRecord> create(@RequestBody OfferRecord request) {
        offerRecordService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<OfferRecord> update(@PathVariable Long id, @RequestBody OfferRecord request) {
        request.setId(id);
        offerRecordService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        offerRecordService.removeById(id);
        return Result.success();
    }
}
