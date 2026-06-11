package com.bishefactory.generated.backend.service;

import com.baomidou.mybatisplus.extension.service.IService;
import com.bishefactory.generated.backend.dto.ComposeExamPaperRequest;
import com.bishefactory.generated.backend.dto.ComposeExamPaperResult;
import com.bishefactory.generated.backend.entity.ExamPaper;

public interface ExamPaperService extends IService<ExamPaper> {
    ComposeExamPaperResult compose(ComposeExamPaperRequest request);
}
