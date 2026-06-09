package com.bishefactory.generated.backend.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.bishefactory.generated.backend.common.PageResult;
import com.bishefactory.generated.backend.common.Result;
import com.bishefactory.generated.backend.entity.StudentProfile;
import com.bishefactory.generated.backend.service.StudentProfileService;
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
@RequestMapping("/api/student-profile")
public class StudentProfileController {

    private final StudentProfileService studentProfileService;

    public StudentProfileController(StudentProfileService studentProfileService) {
        this.studentProfileService = studentProfileService;
    }

    @GetMapping
    public Result<PageResult<StudentProfile>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {
        Page<StudentProfile> page = studentProfileService.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }

    @GetMapping("/{id}")
    public Result<StudentProfile> getById(@PathVariable Long id) {
        return Result.success(studentProfileService.getById(id));
    }

    @PostMapping
    public Result<StudentProfile> create(@RequestBody StudentProfile request) {
        studentProfileService.save(request);
        return Result.success(request);
    }

    @PutMapping("/{id}")
    public Result<StudentProfile> update(@PathVariable Long id, @RequestBody StudentProfile request) {
        request.setId(id);
        studentProfileService.updateById(request);
        return Result.success(request);
    }

    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        studentProfileService.removeById(id);
        return Result.success();
    }
}
