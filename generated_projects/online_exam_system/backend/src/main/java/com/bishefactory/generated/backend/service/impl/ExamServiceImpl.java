package com.bishefactory.generated.backend.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.bishefactory.generated.backend.dto.PublishExamRequest;
import com.bishefactory.generated.backend.dto.PublishExamResult;
import com.bishefactory.generated.backend.entity.Exam;
import com.bishefactory.generated.backend.entity.ExamPaper;
import com.bishefactory.generated.backend.entity.ExamStudent;
import com.bishefactory.generated.backend.entity.SysUser;
import com.bishefactory.generated.backend.mapper.ExamMapper;
import com.bishefactory.generated.backend.service.ExamPaperService;
import com.bishefactory.generated.backend.service.ExamService;
import com.bishefactory.generated.backend.service.ExamStudentService;
import com.bishefactory.generated.backend.service.SysUserService;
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
public class ExamServiceImpl extends ServiceImpl<ExamMapper, Exam> implements ExamService {

    private final ExamPaperService examPaperService;
    private final ExamStudentService examStudentService;
    private final SysUserService sysUserService;

    public ExamServiceImpl(
            ExamPaperService examPaperService,
            ExamStudentService examStudentService,
            SysUserService sysUserService
    ) {
        this.examPaperService = examPaperService;
        this.examStudentService = examStudentService;
        this.sysUserService = sysUserService;
    }

    @Override
    @Transactional
    public PublishExamResult publish(PublishExamRequest request) {
        PublishExamResult result = validatePublishRequest(request);
        if (!result.isValid()) {
            return result;
        }

        ExamPaper paper = examPaperService.getById(request.getPaperId());
        LocalDateTime now = LocalDateTime.now();
        Exam exam = new Exam();
        exam.setExamName(request.getExamName());
        exam.setPaperId(request.getPaperId());
        exam.setSubjectId(paper.getSubjectId());
        exam.setCreatorId(request.getCreatorId());
        exam.setStartTime(request.getStartTime());
        exam.setEndTime(request.getEndTime());
        exam.setDurationMinutes(request.getDurationMinutes());
        exam.setAllowSubmitTimes(request.getAllowSubmitTimes() == null ? 1 : request.getAllowSubmitTimes());
        exam.setStatus(1);
        exam.setRemark(request.getRemark());
        exam.setCreateTime(now);
        exam.setUpdateTime(now);
        exam.setIsDeleted(0);
        save(exam);

        List<ExamStudent> assignments = new ArrayList<>();
        Map<Long, SysUser> targetStudents = resolveTargetStudents(request);
        Set<Long> classAssignIds = new HashSet<>(safeList(request.getClassIds()));
        for (SysUser student : targetStudents.values()) {
            ExamStudent assignment = new ExamStudent();
            assignment.setExamId(exam.getId());
            assignment.setStudentId(student.getId());
            assignment.setClassId(student.getClassId());
            assignment.setAssignType(classAssignIds.contains(student.getClassId()) ? 1 : 2);
            assignment.setStatus(0);
            assignment.setCreateTime(now);
            assignment.setUpdateTime(now);
            assignment.setIsDeleted(0);
            assignments.add(assignment);
        }
        examStudentService.saveBatch(assignments);

        result.setExamId(exam.getId());
        result.setPaperId(paper.getId());
        result.setSubjectId(paper.getSubjectId());
        result.setAssignedStudentCount(assignments.size());
        result.getWarnings().add("Exam has been published for " + assignments.size() + " students.");
        return result;
    }

    private PublishExamResult validatePublishRequest(PublishExamRequest request) {
        PublishExamResult result = new PublishExamResult();
        result.setValid(false);
        if (request == null) {
            result.getErrors().add("Request body is required.");
            return result;
        }

        result.setPaperId(request.getPaperId());
        if (isBlank(request.getExamName())) {
            result.getErrors().add("Exam name is required.");
        }
        if (request.getPaperId() == null) {
            result.getErrors().add("Paper is required.");
        } else {
            ExamPaper paper = examPaperService.getById(request.getPaperId());
            if (paper == null || Integer.valueOf(1).equals(paper.getIsDeleted())) {
                result.getErrors().add("Paper does not exist or has been deleted.");
            } else if (!Integer.valueOf(1).equals(paper.getStatus())) {
                result.getErrors().add("Paper is not enabled.");
            } else {
                result.setSubjectId(paper.getSubjectId());
            }
        }
        if (request.getCreatorId() == null) {
            result.getErrors().add("Creator is required.");
        }
        if (request.getStartTime() == null || request.getEndTime() == null) {
            result.getErrors().add("Start time and end time are required.");
        } else if (!request.getStartTime().isBefore(request.getEndTime())) {
            result.getErrors().add("Start time must be before end time.");
        }
        if (request.getDurationMinutes() == null || request.getDurationMinutes() <= 0) {
            result.getErrors().add("Duration must be greater than zero.");
        }
        if (isEmpty(request.getClassIds()) && isEmpty(request.getStudentIds())) {
            result.getErrors().add("At least one class or student target is required.");
        }

        List<Long> duplicateStudents = findDuplicates(safeList(request.getStudentIds()));
        if (!duplicateStudents.isEmpty()) {
            result.getErrors().add("Duplicate student ids: " + duplicateStudents);
        }

        Map<Long, SysUser> targetStudents = resolveTargetStudents(request);
        if (targetStudents.isEmpty()) {
            result.getErrors().add("No enabled students can be assigned.");
        }
        result.setAssignedStudentIds(new ArrayList<>(targetStudents.keySet()));
        result.setAssignedStudentCount(targetStudents.size());
        result.setValid(result.getErrors().isEmpty());
        return result;
    }

    private Map<Long, SysUser> resolveTargetStudents(PublishExamRequest request) {
        Map<Long, SysUser> students = new LinkedHashMap<>();
        if (request == null) {
            return students;
        }
        List<Long> classIds = safeList(request.getClassIds());
        if (!classIds.isEmpty()) {
            List<SysUser> classStudents = sysUserService.list(
                    new LambdaQueryWrapper<SysUser>()
                            .in(SysUser::getClassId, classIds)
                            .eq(SysUser::getRoleType, 3)
                            .eq(SysUser::getStatus, 1)
                            .eq(SysUser::getIsDeleted, 0)
            );
            for (SysUser student : classStudents) {
                students.put(student.getId(), student);
            }
        }
        List<Long> studentIds = safeList(request.getStudentIds());
        if (!studentIds.isEmpty()) {
            List<SysUser> directStudents = sysUserService.list(
                    new LambdaQueryWrapper<SysUser>()
                            .in(SysUser::getId, studentIds)
                            .eq(SysUser::getRoleType, 3)
                            .eq(SysUser::getStatus, 1)
                            .eq(SysUser::getIsDeleted, 0)
            );
            for (SysUser student : directStudents) {
                students.put(student.getId(), student);
            }
        }
        return students;
    }

    private List<Long> safeList(List<Long> values) {
        return values == null ? List.of() : values;
    }

    private boolean isEmpty(List<Long> values) {
        return values == null || values.isEmpty();
    }

    private List<Long> findDuplicates(List<Long> values) {
        Set<Long> seen = new HashSet<>();
        Set<Long> duplicates = new HashSet<>();
        for (Long value : values) {
            if (value != null && !seen.add(value)) {
                duplicates.add(value);
            }
        }
        return new ArrayList<>(duplicates);
    }

    private boolean isBlank(String value) {
        return value == null || value.trim().isEmpty();
    }
}
