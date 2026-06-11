package com.bishefactory.generated.backend.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.bishefactory.generated.backend.dto.ExamScoreStatResult;
import com.bishefactory.generated.backend.entity.Exam;
import com.bishefactory.generated.backend.entity.ExamRecord;
import com.bishefactory.generated.backend.entity.ExamStudent;
import com.bishefactory.generated.backend.service.ExamRecordService;
import com.bishefactory.generated.backend.service.ExamService;
import com.bishefactory.generated.backend.service.ExamStudentService;
import com.bishefactory.generated.backend.service.ScoreStatService;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.springframework.stereotype.Service;

@Service
public class ScoreStatServiceImpl implements ScoreStatService {

    private final ExamService examService;
    private final ExamStudentService examStudentService;
    private final ExamRecordService examRecordService;

    public ScoreStatServiceImpl(
            ExamService examService,
            ExamStudentService examStudentService,
            ExamRecordService examRecordService
    ) {
        this.examService = examService;
        this.examStudentService = examStudentService;
        this.examRecordService = examRecordService;
    }

    @Override
    public ExamScoreStatResult examScore(Long examId) {
        List<Exam> exams = loadExams(examId);
        List<Long> examIds = exams.stream().map(Exam::getId).toList();
        if (examIds.isEmpty()) {
            return new ExamScoreStatResult();
        }

        List<ExamStudent> assignments = examStudentService.list(
                new LambdaQueryWrapper<ExamStudent>()
                        .in(ExamStudent::getExamId, examIds)
                        .eq(ExamStudent::getIsDeleted, 0)
        );
        List<ExamRecord> records = examRecordService.list(
                new LambdaQueryWrapper<ExamRecord>()
                        .in(ExamRecord::getExamId, examIds)
                        .eq(ExamRecord::getIsDeleted, 0)
                        .ne(ExamRecord::getRecordStatus, 3)
        );

        ExamScoreStatResult result = new ExamScoreStatResult();
        result.setExamCount(exams.size());
        result.setAssignedStudentCount(assignments.size());
        result.setSubmittedStudentCount(records.size());
        result.setAverageScore(average(records));
        result.setHighestScore(highest(records));
        result.setPassRate(passRate(records));
        result.setExams(buildExamItems(exams, assignments, records));
        result.setClasses(buildClassItems(assignments, records));
        return result;
    }

    private List<Exam> loadExams(Long examId) {
        LambdaQueryWrapper<Exam> wrapper = new LambdaQueryWrapper<Exam>()
                .eq(Exam::getIsDeleted, 0)
                .orderByDesc(Exam::getCreateTime);
        if (examId != null) {
            wrapper.eq(Exam::getId, examId);
        }
        return examService.list(wrapper);
    }

    private List<ExamScoreStatResult.ExamScoreItem> buildExamItems(
            List<Exam> exams,
            List<ExamStudent> assignments,
            List<ExamRecord> records
    ) {
        List<ExamScoreStatResult.ExamScoreItem> items = new ArrayList<>();
        for (Exam exam : exams) {
            List<ExamStudent> examAssignments = assignments.stream()
                    .filter(item -> exam.getId().equals(item.getExamId()))
                    .toList();
            List<ExamRecord> examRecords = records.stream()
                    .filter(item -> exam.getId().equals(item.getExamId()))
                    .toList();
            ExamScoreStatResult.ExamScoreItem item = new ExamScoreStatResult.ExamScoreItem();
            item.setExamId(exam.getId());
            item.setExamName(exam.getExamName());
            item.setSubjectId(exam.getSubjectId());
            item.setAssignedCount(examAssignments.size());
            item.setSubmittedCount(examRecords.size());
            item.setAverageScore(average(examRecords));
            item.setHighestScore(highest(examRecords));
            item.setPassRate(passRate(examRecords));
            items.add(item);
        }
        return items;
    }

    private List<ExamScoreStatResult.ClassScoreItem> buildClassItems(
            List<ExamStudent> assignments,
            List<ExamRecord> records
    ) {
        Map<Long, List<ExamStudent>> assignmentsByClass = new LinkedHashMap<>();
        for (ExamStudent assignment : assignments) {
            Long classId = assignment.getClassId() == null ? 0L : assignment.getClassId();
            assignmentsByClass.computeIfAbsent(classId, key -> new ArrayList<>()).add(assignment);
        }

        Map<String, ExamRecord> recordByExamAndStudent = new HashMap<>();
        for (ExamRecord record : records) {
            recordByExamAndStudent.put(record.getExamId() + ":" + record.getStudentId(), record);
        }

        List<ExamScoreStatResult.ClassScoreItem> items = new ArrayList<>();
        for (Map.Entry<Long, List<ExamStudent>> entry : assignmentsByClass.entrySet()) {
            List<ExamRecord> classRecords = new ArrayList<>();
            for (ExamStudent assignment : entry.getValue()) {
                ExamRecord record = recordByExamAndStudent.get(assignment.getExamId() + ":" + assignment.getStudentId());
                if (record != null) {
                    classRecords.add(record);
                }
            }
            ExamScoreStatResult.ClassScoreItem item = new ExamScoreStatResult.ClassScoreItem();
            item.setClassId(entry.getKey());
            item.setAssignedCount(entry.getValue().size());
            item.setSubmittedCount(classRecords.size());
            item.setAverageScore(average(classRecords));
            item.setHighestScore(highest(classRecords));
            item.setPassRate(passRate(classRecords));
            items.add(item);
        }
        return items;
    }

    private BigDecimal average(List<ExamRecord> records) {
        if (records.isEmpty()) {
            return BigDecimal.ZERO;
        }
        BigDecimal total = BigDecimal.ZERO;
        for (ExamRecord record : records) {
            total = total.add(score(record));
        }
        return total.divide(BigDecimal.valueOf(records.size()), 2, RoundingMode.HALF_UP);
    }

    private BigDecimal highest(List<ExamRecord> records) {
        BigDecimal highest = BigDecimal.ZERO;
        for (ExamRecord record : records) {
            BigDecimal score = score(record);
            if (score.compareTo(highest) > 0) {
                highest = score;
            }
        }
        return highest;
    }

    private BigDecimal passRate(List<ExamRecord> records) {
        if (records.isEmpty()) {
            return BigDecimal.ZERO;
        }
        long passed = records.stream().filter(record -> Integer.valueOf(1).equals(record.getIsPassed())).count();
        return BigDecimal.valueOf(passed)
                .multiply(BigDecimal.valueOf(100))
                .divide(BigDecimal.valueOf(records.size()), 2, RoundingMode.HALF_UP);
    }

    private BigDecimal score(ExamRecord record) {
        return record.getTotalScore() == null ? BigDecimal.ZERO : record.getTotalScore();
    }
}
