package com.bishefactory.generated.backend.service;

import com.baomidou.mybatisplus.extension.service.IService;
import com.bishefactory.generated.backend.dto.PublishExamRequest;
import com.bishefactory.generated.backend.dto.PublishExamResult;
import com.bishefactory.generated.backend.entity.Exam;

public interface ExamService extends IService<Exam> {
    PublishExamResult publish(PublishExamRequest request);
}
