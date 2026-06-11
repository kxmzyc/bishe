package com.bishefactory.generated.backend.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.bishefactory.generated.backend.dto.ComposeExamPaperRequest;
import com.bishefactory.generated.backend.dto.ComposeExamPaperResult;
import com.bishefactory.generated.backend.entity.ExamPaper;
import com.bishefactory.generated.backend.entity.ExamPaperQuestion;
import com.bishefactory.generated.backend.entity.Question;
import com.bishefactory.generated.backend.mapper.ExamPaperMapper;
import com.bishefactory.generated.backend.service.ExamPaperQuestionService;
import com.bishefactory.generated.backend.service.ExamPaperService;
import com.bishefactory.generated.backend.service.QuestionService;
import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class ExamPaperServiceImpl extends ServiceImpl<ExamPaperMapper, ExamPaper> implements ExamPaperService {

    private final QuestionService questionService;
    private final ExamPaperQuestionService examPaperQuestionService;

    public ExamPaperServiceImpl(
            QuestionService questionService,
            ExamPaperQuestionService examPaperQuestionService
    ) {
        this.questionService = questionService;
        this.examPaperQuestionService = examPaperQuestionService;
    }

    @Override
    @Transactional
    public ComposeExamPaperResult compose(ComposeExamPaperRequest request) {
        ComposeExamPaperResult result = validateComposition(request);
        if (!result.isValid()) {
            return result;
        }

        LocalDateTime now = LocalDateTime.now();
        ExamPaper paper = new ExamPaper();
        paper.setPaperName(request.getPaperName());
        paper.setSubjectId(request.getSubjectId());
        paper.setCreatorId(request.getCreatorId());
        paper.setTotalScore(result.getActualTotalScore());
        paper.setPassScore(request.getPassScore());
        paper.setQuestionCount(result.getQuestionCount());
        paper.setPaperType(request.getPaperType() == null ? 1 : request.getPaperType());
        paper.setStatus(request.getStatus() == null ? 1 : request.getStatus());
        paper.setDescription(request.getDescription());
        paper.setCreateTime(now);
        paper.setUpdateTime(now);
        paper.setIsDeleted(0);
        save(paper);

        List<ExamPaperQuestion> relations = new ArrayList<>();
        int index = 1;
        for (ComposeExamPaperRequest.QuestionItem item : request.getQuestions()) {
            ExamPaperQuestion relation = new ExamPaperQuestion();
            relation.setPaperId(paper.getId());
            relation.setQuestionId(item.getQuestionId());
            relation.setQuestionScore(item.getQuestionScore());
            relation.setSortOrder(item.getSortOrder() == null ? index : item.getSortOrder());
            relation.setCreateTime(now);
            relation.setUpdateTime(now);
            relation.setIsDeleted(0);
            relations.add(relation);
            index++;
        }
        examPaperQuestionService.saveBatch(relations);
        result.setPaperId(paper.getId());
        result.getWarnings().add("Paper has been created.");
        return result;
    }

    private ComposeExamPaperResult validateComposition(ComposeExamPaperRequest request) {
        ComposeExamPaperResult result = new ComposeExamPaperResult();
        result.setValid(false);

        if (request == null) {
            result.getErrors().add("Request body is required.");
            return result;
        }
        result.setSubjectId(request.getSubjectId());
        if (isBlank(request.getPaperName())) {
            result.getErrors().add("Paper name is required.");
        }
        if (request.getSubjectId() == null) {
            result.getErrors().add("Subject is required.");
        }
        if (request.getExpectedTotalScore() == null || request.getExpectedTotalScore().compareTo(BigDecimal.ZERO) <= 0) {
            result.getErrors().add("Expected total score must be greater than zero.");
        }
        if (request.getQuestions() == null || request.getQuestions().isEmpty()) {
            result.getErrors().add("At least one question is required.");
            return result;
        }

        Set<Long> seenQuestionIds = new HashSet<>();
        Set<Long> duplicateQuestionIds = new HashSet<>();
        List<Long> requestedIds = new ArrayList<>();
        BigDecimal actualTotalScore = BigDecimal.ZERO;
        int line = 1;
        for (ComposeExamPaperRequest.QuestionItem item : request.getQuestions()) {
            if (item == null || item.getQuestionId() == null) {
                result.getErrors().add("Question row " + line + " requires questionId.");
            } else {
                requestedIds.add(item.getQuestionId());
                if (!seenQuestionIds.add(item.getQuestionId())) {
                    duplicateQuestionIds.add(item.getQuestionId());
                }
            }
            if (item == null || item.getQuestionScore() == null || item.getQuestionScore().compareTo(BigDecimal.ZERO) <= 0) {
                result.getErrors().add("Question row " + line + " requires a positive score.");
            } else {
                actualTotalScore = actualTotalScore.add(item.getQuestionScore());
            }
            line++;
        }
        result.setActualTotalScore(actualTotalScore);
        result.setQuestionCount(request.getQuestions().size());
        if (!duplicateQuestionIds.isEmpty()) {
            result.getErrors().add("Duplicate question ids: " + duplicateQuestionIds);
        }

        Map<Long, Question> questionMap = new LinkedHashMap<>();
        if (!requestedIds.isEmpty()) {
            List<Question> questions = questionService.list(
                    new LambdaQueryWrapper<Question>()
                            .in(Question::getId, requestedIds)
                            .eq(Question::getIsDeleted, 0)
            );
            for (Question question : questions) {
                questionMap.put(question.getId(), question);
            }
        }

        Map<Integer, Integer> typeCounts = new LinkedHashMap<>();
        for (Long questionId : requestedIds) {
            Question question = questionMap.get(questionId);
            if (question == null) {
                result.getErrors().add("Question does not exist or has been deleted: " + questionId);
                continue;
            }
            if (!Integer.valueOf(1).equals(question.getStatus())) {
                result.getErrors().add("Question is not enabled: " + questionId);
            }
            if (request.getSubjectId() != null && !request.getSubjectId().equals(question.getSubjectId())) {
                result.getErrors().add("Question subject mismatch: " + questionId);
            }
            Integer type = question.getQuestionType();
            typeCounts.put(type, typeCounts.getOrDefault(type, 0) + 1);
        }
        result.setTypeCounts(typeCounts);

        if (request.getExpectedTotalScore() != null && actualTotalScore.compareTo(request.getExpectedTotalScore()) != 0) {
            result.getErrors().add("Actual total score " + actualTotalScore + " does not match expected score " + request.getExpectedTotalScore() + ".");
        }
        if (request.getTypeQuotas() != null && !request.getTypeQuotas().isEmpty()) {
            for (Map.Entry<Integer, Integer> entry : request.getTypeQuotas().entrySet()) {
                Integer expected = entry.getValue() == null ? 0 : entry.getValue();
                Integer actual = typeCounts.getOrDefault(entry.getKey(), 0);
                if (!actual.equals(expected)) {
                    result.getErrors().add("Question type " + entry.getKey() + " count is " + actual + ", expected " + expected + ".");
                }
            }
        }
        if (request.getPassScore() != null && request.getExpectedTotalScore() != null
                && request.getPassScore().compareTo(request.getExpectedTotalScore()) > 0) {
            result.getErrors().add("Pass score cannot be greater than expected total score.");
        }

        result.setValid(result.getErrors().isEmpty());
        return result;
    }

    private boolean isBlank(String value) {
        return value == null || value.trim().isEmpty();
    }
}
