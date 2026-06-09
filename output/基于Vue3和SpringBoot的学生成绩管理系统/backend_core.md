## 1. `ExamSubmissionServiceImpl.java`

```java
package com.example.grade.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.example.grade.dto.ExamSubmitDTO;
import com.example.grade.dto.ExamSubmitDTO.AnswerDTO;
import com.example.grade.entity.*;
import com.example.grade.enums.ExamStatus;
import com.example.grade.enums.QuestionType;
import com.example.grade.enums.SubmissionStatus;
import com.example.grade.exception.BusinessException;
import com.example.grade.mapper.*;
import com.example.grade.service.ExamSubmissionService;
import lombok.RequiredArgsConstructor;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDateTime;
import java.util.*;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * 考试交卷与自动计分核心业务实现。
 *
 * 适用场景：
 * 1. 学生在线考试交卷；
 * 2. 客观题自动判分；
 * 3. 主观题进入待批阅状态；
 * 4. 防止重复交卷；
 * 5. 防止越权提交非本人考试；
 * 6. 防止考试结束后非法提交；
 * 7. 使用数据库唯一索引与状态更新保证并发安全。
 *
 * 数据库建议：
 * 1. exam_submission 表增加唯一索引 uk_exam_student(exam_id, student_id)；
 * 2. exam_submission_answer 表增加唯一索引 uk_submission_question(submission_id, question_id)；
 */
@Service
@RequiredArgsConstructor
@Transactional(rollbackFor = Exception.class)
public class ExamSubmissionServiceImpl implements ExamSubmissionService {

    private final ExamMapper examMapper;
    private final ExamQuestionMapper examQuestionMapper;
    private final ExamPaperQuestionMapper examPaperQuestionMapper;
    private final ExamSubmissionMapper examSubmissionMapper;
    private final ExamSubmissionAnswerMapper examSubmissionAnswerMapper;
    private final StudentCourseMapper studentCourseMapper;
    private final GradeRecordMapper gradeRecordMapper;

    /**
     * 学生交卷。
     *
     * @param studentId 当前登录学生ID，必须来自认证上下文，不能由前端自由传入
     * @param dto       交卷参数
     * @return submissionId
     */
    @Override
    public Long submitExam(Long studentId, ExamSubmitDTO dto) {
        if (studentId == null) {
            throw new BusinessException("当前登录学生不存在");
        }
        if (dto == null || dto.getExamId() == null) {
            throw new BusinessException("考试ID不能为空");
        }
        if (dto.getAnswers() == null || dto.getAnswers().isEmpty()) {
            throw new BusinessException("答案不能为空");
        }

        Exam exam = examMapper.selectById(dto.getExamId());
        if (exam == null) {
            throw new BusinessException("考试不存在");
        }

        validateExamCanSubmit(exam, studentId);

        /*
         * 并发控制说明：
         * 1. 先查询是否已交卷，用于快速失败；
         * 2. 真正防重复依赖数据库唯一索引 uk_exam_student(exam_id, student_id)；
         * 3. 即使学生快速点击多次提交，只有一个事务能插入成功。
         */
        boolean submitted = examSubmissionMapper.exists(
                new LambdaQueryWrapper<ExamSubmission>()
                        .eq(ExamSubmission::getExamId, exam.getId())
                        .eq(ExamSubmission::getStudentId, studentId)
        );
        if (submitted) {
            throw new BusinessException("该考试已交卷，请勿重复提交");
        }

        List<ExamPaperQuestion> paperQuestions = examPaperQuestionMapper.selectList(
                new LambdaQueryWrapper<ExamPaperQuestion>()
                        .eq(ExamPaperQuestion::getExamId, exam.getId())
                        .orderByAsc(ExamPaperQuestion::getSortNo)
        );
        if (paperQuestions.isEmpty()) {
            throw new BusinessException("试卷未配置题目，不能交卷");
        }

        Map<Long, ExamPaperQuestion> paperQuestionMap = paperQuestions.stream()
                .collect(Collectors.toMap(ExamPaperQuestion::getQuestionId, Function.identity()));

        List<Long> questionIds = paperQuestions.stream()
                .map(ExamPaperQuestion::getQuestionId)
                .toList();

        List<ExamQuestion> questions = examQuestionMapper.selectBatchIds(questionIds);
        if (questions.size() != questionIds.size()) {
            throw new BusinessException("试卷题目数据不完整，请联系管理员");
        }

        Map<Long, ExamQuestion> questionMap = questions.stream()
                .collect(Collectors.toMap(ExamQuestion::getId, Function.identity()));

        Map<Long, AnswerDTO> answerMap = normalizeAndValidateAnswers(dto.getAnswers(), paperQuestionMap);

        BigDecimal objectiveScore = BigDecimal.ZERO;
        BigDecimal subjectiveTotalScore = BigDecimal.ZERO;
        boolean hasSubjectiveQuestion = false;

        List<ExamSubmissionAnswer> answerEntities = new ArrayList<>();

        for (ExamPaperQuestion paperQuestion : paperQuestions) {
            Long questionId = paperQuestion.getQuestionId();
            ExamQuestion question = questionMap.get(questionId);
            AnswerDTO answerDTO = answerMap.get(questionId);

            BigDecimal questionScore = paperQuestion.getScore();
            if (questionScore == null || questionScore.compareTo(BigDecimal.ZERO) <= 0) {
                throw new BusinessException("题目分值配置错误，questionId=" + questionId);
            }

            ExamSubmissionAnswer answer = new ExamSubmissionAnswer();
            answer.setQuestionId(questionId);
            answer.setQuestionType(question.getQuestionType());
            answer.setFullScore(questionScore);
            answer.setChoiceAnswer(answerDTO == null ? null : trimToNull(answerDTO.getChoiceAnswer()));
            answer.setSubjectiveAnswer(answerDTO == null ? null : trimToNull(answerDTO.getSubjectiveAnswer()));
            answer.setCreatedAt(LocalDateTime.now());

            if (isObjective(question.getQuestionType())) {
                BigDecimal score = calculateObjectiveScore(question, questionScore, answer.getChoiceAnswer());
                answer.setAutoScore(score);
                answer.setFinalScore(score);
                answer.setCorrect(score.compareTo(questionScore) == 0);
                answer.setNeedManualReview(false);
                objectiveScore = objectiveScore.add(score);
            } else {
                hasSubjectiveQuestion = true;
                subjectiveTotalScore = subjectiveTotalScore.add(questionScore);

                /*
                 * 主观题不能自动给分，进入教师批阅流程。
                 * finalScore 暂时为空，避免被误认为已完成评分。
                 */
                answer.setAutoScore(BigDecimal.ZERO);
                answer.setFinalScore(null);
                answer.setCorrect(null);
                answer.setNeedManualReview(true);
            }

            answerEntities.add(answer);
        }

        ExamSubmission submission = new ExamSubmission();
        submission.setExamId(exam.getId());
        submission.setCourseId(exam.getCourseId());
        submission.setStudentId(studentId);
        submission.setObjectiveScore(objectiveScore);
        submission.setSubjectiveScore(BigDecimal.ZERO);
        submission.setTotalScore(hasSubjectiveQuestion ? null : objectiveScore);
        submission.setStatus(hasSubjectiveQuestion
                ? SubmissionStatus.WAIT_MANUAL_REVIEW.name()
                : SubmissionStatus.GRADED.name());
        submission.setSubmittedAt(LocalDateTime.now());
        submission.setCreatedAt(LocalDateTime.now());
        submission.setUpdatedAt(LocalDateTime.now());

        try {
            examSubmissionMapper.insert(submission);
        } catch (DuplicateKeyException ex) {
            throw new BusinessException("该考试已交卷，请勿重复提交");
        }

        for (ExamSubmissionAnswer answer : answerEntities) {
            answer.setSubmissionId(submission.getId());
            examSubmissionAnswerMapper.insert(answer);
        }

        /*
         * 如果没有主观题，交卷即完成计分，直接同步到成绩记录。
         * 如果存在主观题，等待教师批阅完成后再汇总写入成绩。
         */
        if (!hasSubjectiveQuestion) {
            upsertExamGradeRecord(
                    exam,
                    studentId,
                    objectiveScore,
                    "系统自动计分：客观题总分=" + objectiveScore
            );
        }

        return submission.getId();
    }

    /**
     * 教师批阅主观题后重新汇总成绩。
     *
     * 该方法通常由教师批阅所有主观题后调用。
     * 为保证状态安全，只允许 WAIT_MANUAL_REVIEW 状态变更为 GRADED。
     *
     * @param teacherId    当前教师ID
     * @param submissionId 交卷记录ID
     */
    @Override
    public void finishManualReview(Long teacherId, Long submissionId) {
        if (teacherId == null) {
            throw new BusinessException("当前登录教师不存在");
        }
        if (submissionId == null) {
            throw new BusinessException("交卷记录ID不能为空");
        }

        ExamSubmission submission = examSubmissionMapper.selectById(submissionId);
        if (submission == null) {
            throw new BusinessException("交卷记录不存在");
        }

        Exam exam = examMapper.selectById(submission.getExamId());
        if (exam == null) {
            throw new BusinessException("考试不存在");
        }

        /*
         * 权限边界：
         * 只有本课程任课教师可以完成该考试批阅。
         * 这里假设 Exam.teacherId 为该考试负责教师。
         */
        if (!Objects.equals(exam.getTeacherId(), teacherId)) {
            throw new BusinessException("无权批阅非本人负责的考试");
        }

        if (!SubmissionStatus.WAIT_MANUAL_REVIEW.name().equals(submission.getStatus())) {
            throw new BusinessException("当前交卷状态不允许完成批阅");
        }

        List<ExamSubmissionAnswer> answers = examSubmissionAnswerMapper.selectList(
                new LambdaQueryWrapper<ExamSubmissionAnswer>()
                        .eq(ExamSubmissionAnswer::getSubmissionId, submissionId)
        );

        if (answers.isEmpty()) {
            throw new BusinessException("交卷答案不存在");
        }

        BigDecimal objectiveScore = BigDecimal.ZERO;
        BigDecimal subjectiveScore = BigDecimal.ZERO;

        for (ExamSubmissionAnswer answer : answers) {
            if (Boolean.TRUE.equals(answer.getNeedManualReview())) {
                if (answer.getFinalScore() == null) {
                    throw new BusinessException("存在未批阅的主观题，questionId=" + answer.getQuestionId());
                }
                if (answer.getFinalScore().compareTo(BigDecimal.ZERO) < 0
                        || answer.getFinalScore().compareTo(answer.getFullScore()) > 0) {
                    throw new BusinessException("主观题得分超出允许范围，questionId=" + answer.getQuestionId());
                }
                subjectiveScore = subjectiveScore.add(answer.getFinalScore());
            } else {
                objectiveScore = objectiveScore.add(nullToZero(answer.getFinalScore()));
            }
        }

        BigDecimal totalScore = objectiveScore.add(subjectiveScore).setScale(2, RoundingMode.HALF_UP);

        /*
         * 状态机并发控制：
         * 使用 where id = ? and status = WAIT_MANUAL_REVIEW 作为乐观状态锁。
         * 若两个教师端重复点击完成批阅，只有第一个事务能更新成功。
         */
        int updated = examSubmissionMapper.update(
                null,
                new LambdaUpdateWrapper<ExamSubmission>()
                        .set(ExamSubmission::getObjectiveScore, objectiveScore)
                        .set(ExamSubmission::getSubjectiveScore, subjectiveScore)
                        .set(ExamSubmission::getTotalScore, totalScore)
                        .set(ExamSubmission::getStatus, SubmissionStatus.GRADED.name())
                        .set(ExamSubmission::getUpdatedAt, LocalDateTime.now())
                        .eq(ExamSubmission::getId, submissionId)
                        .eq(ExamSubmission::getStatus, SubmissionStatus.WAIT_MANUAL_REVIEW.name())
        );

        if (updated != 1) {
            throw new BusinessException("交卷状态已变化，请刷新后重试");
        }

        upsertExamGradeRecord(
                exam,
                submission.getStudentId(),
                totalScore,
                "教师完成主观题批阅：客观题=" + objectiveScore + "，主观题=" + subjectiveScore
        );
    }

    private void validateExamCanSubmit(Exam exam, Long studentId) {
        if (!ExamStatus.PUBLISHED.name().equals(exam.getStatus())) {
            throw new BusinessException("考试未发布，不能交卷");
        }

        LocalDateTime now = LocalDateTime.now();
        if (exam.getStartTime() != null && now.isBefore(exam.getStartTime())) {
            throw new BusinessException("考试尚未开始");
        }

        /*
         * graceMinutes 是迟交宽限分钟数，真实项目中常用于处理网络抖动。
         * 未配置时默认不允许迟交。
         */
        int graceMinutes = exam.getGraceMinutes() == null ? 0 : exam.getGraceMinutes();
        if (exam.getEndTime() != null && now.isAfter(exam.getEndTime().plusMinutes(graceMinutes))) {
            throw new BusinessException("考试已结束，不能交卷");
        }

        boolean enrolled = studentCourseMapper.exists(
                new LambdaQueryWrapper<StudentCourse>()
                        .eq(StudentCourse::getStudentId, studentId)
                        .eq(StudentCourse::getCourseId, exam.getCourseId())
                        .eq(StudentCourse::getDeleted, false)
        );
        if (!enrolled) {
            throw new BusinessException("你未选修该课程，不能参加考试");
        }
    }

    private Map<Long, AnswerDTO> normalizeAndValidateAnswers(
            List<AnswerDTO> answers,
            Map<Long, ExamPaperQuestion> paperQuestionMap
    ) {
        Map<Long, AnswerDTO> answerMap = new HashMap<>();

        for (AnswerDTO answer : answers) {
            if (answer == null || answer.getQuestionId() == null) {
                throw new BusinessException("答案中的题目ID不能为空");
            }

            if (!paperQuestionMap.containsKey(answer.getQuestionId())) {
                throw new BusinessException("提交了非本试卷题目的答案，questionId=" + answer.getQuestionId());
            }

            AnswerDTO old = answerMap.put(answer.getQuestionId(), answer);
            if (old != null) {
                throw new BusinessException("同一题目不能重复提交答案，questionId=" + answer.getQuestionId());
            }
        }

        return answerMap;
    }

    private BigDecimal calculateObjectiveScore(
            ExamQuestion question,
            BigDecimal fullScore,
            String submittedAnswer
    ) {
        String standardAnswer = trimToNull(question.getStandardAnswer());
        String normalizedSubmittedAnswer = trimToNull(submittedAnswer);

        if (standardAnswer == null || normalizedSubmittedAnswer == null) {
            return BigDecimal.ZERO;
        }

        if (QuestionType.SINGLE_CHOICE.name().equals(question.getQuestionType())) {
            return standardAnswer.equalsIgnoreCase(normalizedSubmittedAnswer)
                    ? fullScore
                    : BigDecimal.ZERO;
        }

        if (QuestionType.MULTIPLE_CHOICE.name().equals(question.getQuestionType())) {
            Set<String> standardSet = splitAnswer(standardAnswer);
            Set<String> submittedSet = splitAnswer(normalizedSubmittedAnswer);

            /*
             * 多选题严格判分：
             * 多选、少选、错选均不得分。
             * 若答辩需要体现复杂度，也可扩展为少选按比例给分。
             */
            return standardSet.equals(submittedSet) ? fullScore : BigDecimal.ZERO;
        }

        if (QuestionType.JUDGE.name().equals(question.getQuestionType())) {
            return standardAnswer.equalsIgnoreCase(normalizedSubmittedAnswer)
                    ? fullScore
                    : BigDecimal.ZERO;
        }

        return BigDecimal.ZERO;
    }

    private void upsertExamGradeRecord(
            Exam exam,
            Long studentId,
            BigDecimal score,
            String remark
    ) {
        GradeRecord existed = gradeRecordMapper.selectOne(
                new LambdaQueryWrapper<GradeRecord>()
                        .eq(GradeRecord::getCourseId, exam.getCourseId())
                        .eq(GradeRecord::getStudentId, studentId)
                        .eq(GradeRecord::getSourceType, "EXAM")
                        .eq(GradeRecord::getSourceId, exam.getId())
                        .last("limit 1")
        );

        if (existed == null) {
            GradeRecord record = new GradeRecord();
            record.setCourseId(exam.getCourseId());
            record.setStudentId(studentId);
            record.setSourceType("EXAM");
            record.setSourceId(exam.getId());
            record.setScore(score);
            record.setRemark(remark);
            record.setCreatedAt(LocalDateTime.now());
            record.setUpdatedAt(LocalDateTime.now());
            gradeRecordMapper.insert(record);
            return;
        }

        /*
         * 成绩覆盖需要谨慎：
         * 这里仅允许考试自身评分流程覆盖 EXAM 来源成绩，
         * 不影响平时分、期末总评等其他成绩来源。
         */
        existed.setScore(score);
        existed.setRemark(remark);
        existed.setUpdatedAt(LocalDateTime.now());
        gradeRecordMapper.updateById(existed);
    }

    private boolean isObjective(String questionType) {
        return QuestionType.SINGLE_CHOICE.name().equals(questionType)
                || QuestionType.MULTIPLE_CHOICE.name().equals(questionType)
                || QuestionType.JUDGE.name().equals(questionType);
    }

    private Set<String> splitAnswer(String answer) {
        if (answer == null || answer.isBlank()) {
            return Collections.emptySet();
        }
        return Arrays.stream(answer.split(","))
                .map(String::trim)
                .filter(s -> !s.isBlank())
                .map(String::toUpperCase)
                .collect(Collectors.toCollection(TreeSet::new));
    }

    private String trimToNull(String value) {
        if (value == null) {
            return null;
        }
        String trimmed = value.trim();
        return trimmed.isEmpty() ? null : trimmed;
    }

    private BigDecimal nullToZero(BigDecimal value) {
        return value == null ? BigDecimal.ZERO : value;
    }
}
```

---

## 2. `GradeAuditServiceImpl.java`

```java
package com.example.grade.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.example.grade.dto.CourseGradeSubmitDTO;
import com.example.grade.dto.CourseGradeSubmitDTO.StudentGradeDTO;
import com.example.grade.entity.*;
import com.example.grade.enums.GradeAuditStatus;
import com.example.grade.enums.SemesterCourseStatus;
import com.example.grade.exception.BusinessException;
import com.example.grade.mapper.*;
import com.example.grade.service.GradeAuditService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDateTime;
import java.util.*;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * 课程总评成绩提交与审核流程核心业务实现。
 *
 * 真实业务复杂点：
 * 1. 任课教师只能提交自己课程的成绩；
 * 2. 课程必须处于允许录入成绩的状态；
 * 3. 成绩项权重必须合法；
 * 4. 学生必须属于该课程；
 * 5. 同一课程同一学期只能存在一个进行中的审核单；
 * 6. 成绩提交后进入审核流，审核通过后才能发布；
 * 7. 使用状态机更新防止重复提交、重复审核、并发发布。
 *
 * 数据库建议：
 * 1. grade_audit 表增加唯一约束 uk_course_semester_active(course_id, semester_id, active_flag)；
 * 2. final_grade 表增加唯一索引 uk_course_semester_student(course_id, semester_id, student_id)；
 * 3. grade_audit 表增加 version 字段用于乐观锁。
 */
@Service
@RequiredArgsConstructor
@Transactional(rollbackFor = Exception.class)
public class GradeAuditServiceImpl implements GradeAuditService {

    private final CourseMapper courseMapper;
    private final SemesterCourseMapper semesterCourseMapper;
    private final CourseTeacherMapper courseTeacherMapper;
    private final StudentCourseMapper studentCourseMapper;
    private final GradeAuditMapper gradeAuditMapper;
    private final GradeAuditItemMapper gradeAuditItemMapper;
    private final FinalGradeMapper finalGradeMapper;

    /**
     * 任课教师提交课程总评成绩进入审核。
     *
     * @param teacherId 当前登录教师ID，必须来自认证上下文
     * @param dto       成绩提交参数
     * @return gradeAuditId
     */
    @Override
    public Long submitCourseGrades(Long teacherId, CourseGradeSubmitDTO dto) {
        if (teacherId == null) {
            throw new BusinessException("当前登录教师不存在");
        }
        if (dto == null) {
            throw new BusinessException("提交参数不能为空");
        }
        if (dto.getCourseId() == null || dto.getSemesterId() == null) {
            throw new BusinessException("课程ID和学期ID不能为空");
        }
        if (dto.getStudentGrades() == null || dto.getStudentGrades().isEmpty()) {
            throw new BusinessException("学生成绩明细不能为空");
        }

        Course course = courseMapper.selectById(dto.getCourseId());
        if (course == null) {
            throw new BusinessException("课程不存在");
        }

        validateTeacherPermission(teacherId, dto.getCourseId(), dto.getSemesterId());
        validateSemesterCourseCanSubmit(dto.getCourseId(), dto.getSemesterId());

        /*
         * 防止一个课程在同一学期出现多个待审核单。
         * 这里先做业务查询，最终仍建议依赖数据库唯一约束兜底。
         */
        boolean hasProcessingAudit = gradeAuditMapper.exists(
                new LambdaQueryWrapper<GradeAudit>()
                        .eq(GradeAudit::getCourseId, dto.getCourseId())
                        .eq(GradeAudit::getSemesterId, dto.getSemesterId())
                        .in(GradeAudit::getStatus,
                                GradeAuditStatus.SUBMITTED.name(),
                                GradeAuditStatus.REJECTED.name())
        );
        if (hasProcessingAudit) {
            throw new BusinessException("该课程当前学期已存在待处理成绩审核单");
        }

        List<StudentCourse> selectedStudents = studentCourseMapper.selectList(
                new LambdaQueryWrapper<StudentCourse>()
                        .eq(StudentCourse::getCourseId, dto.getCourseId())
                        .eq(StudentCourse::getSemesterId, dto.getSemesterId())
                        .eq(StudentCourse::getDeleted, false)
        );
        if (selectedStudents.isEmpty()) {
            throw new BusinessException("该课程当前学期没有选课学生，不能提交成绩");
        }

        Set<Long> selectedStudentIds = selectedStudents.stream()
                .map(StudentCourse::getStudentId)
                .collect(Collectors.toSet());

        Map<Long, StudentGradeDTO> gradeMap = validateAndNormalizeStudentGrades(dto.getStudentGrades(), selectedStudentIds);

        /*
         * 真实项目中一般要求教师必须提交所有选课学生成绩，避免遗漏。
         */
        Set<Long> missingStudentIds = selectedStudentIds.stream()
                .filter(id -> !gradeMap.containsKey(id))
                .collect(Collectors.toCollection(TreeSet::new));
        if (!missingStudentIds.isEmpty()) {
            throw new BusinessException("存在未提交成绩的学生，studentIds=" + missingStudentIds);
        }

        validateWeight(dto);

        GradeAudit audit = new GradeAudit();
        audit.setCourseId(dto.getCourseId());
        audit.setSemesterId(dto.getSemesterId());
        audit.setTeacherId(teacherId);
        audit.setStatus(GradeAuditStatus.SUBMITTED.name());
        audit.setRegularWeight(dto.getRegularWeight());
        audit.setMidtermWeight(dto.getMidtermWeight());
        audit.setFinalWeight(dto.getFinalWeight());
        audit.setTotalStudentCount(selectedStudentIds.size());
        audit.setPassCount(0);
        audit.setFailCount(0);
        audit.setAverageScore(BigDecimal.ZERO);
        audit.setSubmitRemark(trimToNull(dto.getSubmitRemark()));
        audit.setVersion(0);
        audit.setSubmittedAt(LocalDateTime.now());
        audit.setCreatedAt(LocalDateTime.now());
        audit.setUpdatedAt(LocalDateTime.now());
        gradeAuditMapper.insert(audit);

        int passCount = 0;
        int failCount = 0;
        BigDecimal totalScoreSum = BigDecimal.ZERO;

        for (StudentGradeDTO studentGrade : gradeMap.values()) {
            BigDecimal totalScore = calculateTotalScore(
                    studentGrade.getRegularScore(),
                    studentGrade.getMidtermScore(),
                    studentGrade.getFinalScore(),
                    dto.getRegularWeight(),
                    dto.getMidtermWeight(),
                    dto.getFinalWeight()
            );

            String gradeLevel = resolveGradeLevel(totalScore);
            boolean passed = totalScore.compareTo(BigDecimal.valueOf(60)) >= 0;

            if (passed) {
                passCount++;
            } else {
                failCount++;
            }
            totalScoreSum = totalScoreSum.add(totalScore);

            GradeAuditItem item = new GradeAuditItem();
            item.setGradeAuditId(audit.getId());
            item.setCourseId(dto.getCourseId());
            item.setSemesterId(dto.getSemesterId());
            item.setStudentId(studentGrade.getStudentId());
            item.setRegularScore(studentGrade.getRegularScore());
            item.setMidtermScore(studentGrade.getMidtermScore());
            item.setFinalScore(studentGrade.getFinalScore());
            item.setTotalScore(totalScore);
            item.setGradeLevel(gradeLevel);
            item.setPassed(passed);
            item.setCreatedAt(LocalDateTime.now());
            gradeAuditItemMapper.insert(item);
        }

        BigDecimal averageScore = totalScoreSum
                .divide(BigDecimal.valueOf(selectedStudentIds.size()), 2, RoundingMode.HALF_UP);

        gradeAuditMapper.update(
                null,
                new LambdaUpdateWrapper<GradeAudit>()
                        .set(GradeAudit::getPassCount, passCount)
                        .set(GradeAudit::getFailCount, failCount)
                        .set(GradeAudit::getAverageScore, averageScore)
                        .set(GradeAudit::getUpdatedAt, LocalDateTime.now())
                        .eq(GradeAudit::getId, audit.getId())
        );

        return audit.getId();
    }

    /**
     * 教务审核课程成绩。
     *
     * @param operatorId   当前教务人员ID
     * @param gradeAuditId 审核单ID
     * @param approve      true=通过，false=驳回
     * @param auditRemark  审核意见
     */
    @Override
    public void auditCourseGrades(Long operatorId, Long gradeAuditId, boolean approve, String auditRemark) {
        if (operatorId == null) {
            throw new BusinessException("当前审核人不存在");
        }
        if (gradeAuditId == null) {
            throw new BusinessException("成绩审核单ID不能为空");
        }

        GradeAudit audit = gradeAuditMapper.selectById(gradeAuditId);
        if (audit == null) {
            throw new BusinessException("成绩审核单不存在");
        }

        if (!GradeAuditStatus.SUBMITTED.name().equals(audit.getStatus())) {
            throw new BusinessException("只有已提交状态的成绩单才能审核");
        }

        if (!approve && trimToNull(auditRemark) == null) {
            throw new BusinessException("驳回时必须填写审核意见");
        }

        String nextStatus = approve
                ? GradeAuditStatus.APPROVED.name()
                : GradeAuditStatus.REJECTED.name();

        /*
         * 状态机并发控制：
         * where id + status + version 形成乐观锁。
         * 可防止两个教务人员同时审核同一个成绩单。
         */
        int updated = gradeAuditMapper.update(
                null,
                new LambdaUpdateWrapper<GradeAudit>()
                        .set(GradeAudit::getStatus, nextStatus)
                        .set(GradeAudit::getAuditorId, operatorId)
                        .set(GradeAudit::getAuditRemark, trimToNull(auditRemark))
                        .set(GradeAudit::getAuditedAt, LocalDateTime.now())
                        .set(GradeAudit::getUpdatedAt, LocalDateTime.now())
                        .set(GradeAudit::getVersion, audit.getVersion() + 1)
                        .eq(GradeAudit::getId, audit.getId())
                        .eq(GradeAudit::getStatus, GradeAuditStatus.SUBMITTED.name())
                        .eq(GradeAudit::getVersion, audit.getVersion())
        );

        if (updated != 1) {
            throw new BusinessException("成绩单状态已变化，请刷新后重试");
        }
    }

    /**
     * 发布已审核通过的课程成绩。
     *
     * 发布后写入 final_grade 表，学生端才能查询。
     *
     * @param operatorId   当前操作人ID，通常为教务人员
     * @param gradeAuditId 审核单ID
     */
    @Override
    public void publishCourseGrades(Long operatorId, Long gradeAuditId) {
        if (operatorId == null) {
            throw new BusinessException("当前操作人不存在");
        }
        if (gradeAuditId == null) {
            throw new BusinessException("成绩审核单ID不能为空");
        }

        GradeAudit audit = gradeAuditMapper.selectById(gradeAuditId);
        if (audit == null) {
            throw new BusinessException("成绩审核单不存在");
        }

        if (!GradeAuditStatus.APPROVED.name().equals(audit.getStatus())) {
            throw new BusinessException("只有审核通过的成绩单才能发布");
        }

        List<GradeAuditItem> items = gradeAuditItemMapper.selectList(
                new LambdaQueryWrapper<GradeAuditItem>()
                        .eq(GradeAuditItem::getGradeAuditId, audit.getId())
        );

        if (items.isEmpty()) {
            throw new BusinessException("成绩审核明细为空，不能发布");
        }

        /*
         * 发布前再次校验人数，防止明细被异常删除。
         */
        if (!Objects.equals(items.size(), audit.getTotalStudentCount())) {
            throw new BusinessException("成绩明细人数与审核单人数不一致，不能发布");
        }

        /*
         * 先抢占状态，防止重复发布。
         * 只有 APPROVED -> PUBLISHED 成功的事务可以继续写 final_grade。
         */
        int locked = gradeAuditMapper.update(
                null,
                new LambdaUpdateWrapper<GradeAudit>()
                        .set(GradeAudit::getStatus, GradeAuditStatus.PUBLISHING.name())
                        .set(GradeAudit::getUpdatedAt, LocalDateTime.now())
                        .set(GradeAudit::getVersion, audit.getVersion() + 1)
                        .eq(GradeAudit::getId, audit.getId())
                        .eq(GradeAudit::getStatus, GradeAuditStatus.APPROVED.name())
                        .eq(GradeAudit::getVersion, audit.getVersion())
        );

        if (locked != 1) {
            throw new BusinessException("成绩单已被其他人处理，请刷新后重试");
        }

        for (GradeAuditItem item : items) {
            upsertFinalGrade(audit, item);
        }

        /*
         * 发布完成：PUBLISHING -> PUBLISHED。
         * 使用状态条件保证发布流程的状态闭环。
         */
        int published = gradeAuditMapper.update(
                null,
                new LambdaUpdateWrapper<GradeAudit>()
                        .set(GradeAudit::getStatus, GradeAuditStatus.PUBLISHED.name())
                        .set(GradeAudit::getPublisherId, operatorId)
                        .set(GradeAudit::getPublishedAt, LocalDateTime.now())
                        .set(GradeAudit::getUpdatedAt, LocalDateTime.now())
                        .set(GradeAudit::getVersion, audit.getVersion() + 2)
                        .eq(GradeAudit::getId, audit.getId())
                        .eq(GradeAudit::getStatus, GradeAuditStatus.PUBLISHING.name())
                        .eq(GradeAudit::getVersion, audit.getVersion() + 1)
        );

        if (published != 1) {
            throw new BusinessException("成绩发布状态异常，请联系管理员");
        }

        /*
         * 发布成功后关闭课程成绩录入。
         * 即使重复调用，也只会影响对应课程学期。
         */
        semesterCourseMapper.update(
                null,
                new LambdaUpdateWrapper<SemesterCourse>()
                        .set(SemesterCourse::getStatus, SemesterCourseStatus.GRADE_PUBLISHED.name())
                        .set(SemesterCourse::getUpdatedAt, LocalDateTime.now())
                        .eq(SemesterCourse::getCourseId, audit.getCourseId())
                        .eq(SemesterCourse::getSemesterId, audit.getSemesterId())
        );
    }

    private void validateTeacherPermission(Long teacherId, Long courseId, Long semesterId) {
        boolean exists = courseTeacherMapper.exists(
                new LambdaQueryWrapper<CourseTeacher>()
                        .eq(CourseTeacher::getTeacherId, teacherId)
                        .eq(CourseTeacher::getCourseId, courseId)
                        .eq(CourseTeacher::getSemesterId, semesterId)
                        .eq(CourseTeacher::getDeleted, false)
        );

        if (!exists) {
            throw new BusinessException("无权提交非本人任教课程的成绩");
        }
    }

    private void validateSemesterCourseCanSubmit(Long courseId, Long semesterId) {
        SemesterCourse semesterCourse = semesterCourseMapper.selectOne(
                new LambdaQueryWrapper<SemesterCourse>()
                        .eq(SemesterCourse::getCourseId, courseId)
                        .eq(SemesterCourse::getSemesterId, semesterId)
                        .last("limit 1")
        );

        if (semesterCourse == null) {
            throw new BusinessException("课程未在当前学期开设");
        }

        if (!SemesterCourseStatus.GRADE_INPUT.name().equals(semesterCourse.getStatus())) {
            throw new BusinessException("当前课程状态不允许录入成绩");
        }
    }

    private Map<Long, StudentGradeDTO> validateAndNormalizeStudentGrades(
            List<StudentGradeDTO> studentGrades,
            Set<Long> selectedStudentIds
    ) {
        Map<Long, StudentGradeDTO> result = new LinkedHashMap<>();

        for (StudentGradeDTO grade : studentGrades) {
            if (grade == null || grade.getStudentId() == null) {
                throw new BusinessException("学生ID不能为空");
            }

            if (!selectedStudentIds.contains(grade.getStudentId())) {
                throw new BusinessException("学生未选修该课程，studentId=" + grade.getStudentId());
            }

            StudentGradeDTO old = result.put(grade.getStudentId(), grade);
            if (old != null) {
                throw new BusinessException("同一学生不能重复提交成绩，studentId=" + grade.getStudentId());
            }

            validateScoreRange("平时成绩", grade.getRegularScore(), grade.getStudentId());
            validateScoreRange("期中成绩", grade.getMidtermScore(), grade.getStudentId());
            validateScoreRange("期末成绩", grade.getFinalScore(), grade.getStudentId());
        }

        return result;
    }

    private void validateWeight(CourseGradeSubmitDTO dto) {
        validateWeightRange("平时成绩权重", dto.getRegularWeight());
        validateWeightRange("期中成绩权重", dto.getMidtermWeight());
        validateWeightRange("期末成绩权重", dto.getFinalWeight());

        BigDecimal totalWeight = dto.getRegularWeight()
                .add(dto.getMidtermWeight())
                .add(dto.getFinalWeight());

        if (totalWeight.compareTo(BigDecimal.valueOf(100)) != 0) {
            throw new BusinessException("成绩权重之和必须等于100");
        }
    }

    private void validateScoreRange(String name, BigDecimal score, Long studentId) {
        if (score == null) {
            throw new BusinessException(name + "不能为空，studentId=" + studentId);
        }
        if (score.compareTo(BigDecimal.ZERO) < 0 || score.compareTo(BigDecimal.valueOf(100)) > 0) {
            throw new BusinessException(name + "必须在0到100之间，studentId=" + studentId);
        }
    }

    private void validateWeightRange(String name, BigDecimal weight) {
        if (weight == null) {
            throw new BusinessException(name + "不能为空");
        }
        if (weight.compareTo(BigDecimal.ZERO) < 0 || weight.compareTo(BigDecimal.valueOf(100)) > 0) {
            throw new BusinessException(name + "必须在0到100之间");
        }
    }

    private BigDecimal calculateTotalScore(
            BigDecimal regularScore,
            BigDecimal midtermScore,
            BigDecimal finalScore,
            BigDecimal regularWeight,
            BigDecimal midtermWeight,
            BigDecimal finalWeight
    ) {
        return regularScore.multiply(regularWeight)
                .add(midtermScore.multiply(midtermWeight))
                .add(finalScore.multiply(finalWeight))
                .divide(BigDecimal.valueOf(100), 2, RoundingMode.HALF_UP);
    }

    private String resolveGradeLevel(BigDecimal totalScore) {
        if (totalScore.compareTo(BigDecimal.valueOf(90)) >= 0) {
            return "A";
        }
        if (totalScore.compareTo(BigDecimal.valueOf(80)) >= 0) {
            return "B";
        }
        if (totalScore.compareTo(BigDecimal.valueOf(70)) >= 0) {
            return "C";
        }
        if (totalScore.compareTo(BigDecimal.valueOf(60)) >= 0) {
            return "D";
        }
        return "F";
    }

    private void upsertFinalGrade(GradeAudit audit, GradeAuditItem item) {
        FinalGrade existed = finalGradeMapper.selectOne(
                new LambdaQueryWrapper<FinalGrade>()
                        .eq(FinalGrade::getCourseId, audit.getCourseId())
                        .eq(FinalGrade::getSemesterId, audit.getSemesterId())
                        .eq(FinalGrade::getStudentId, item.getStudentId())
                        .last("limit 1")
        );

        if (existed == null) {
            FinalGrade finalGrade = new FinalGrade();
            finalGrade.setCourseId(audit.getCourseId());
            finalGrade.setSemesterId(audit.getSemesterId());
            finalGrade.setStudentId(item.getStudentId());
            finalGrade.setGradeAuditId(audit.getId());
            finalGrade.setRegularScore(item.getRegularScore());
            finalGrade.setMidtermScore(item.getMidtermScore());
            finalGrade.setFinalScore(item.getFinalScore());
            finalGrade.setTotalScore(item.getTotalScore());
            finalGrade.setGradeLevel(item.getGradeLevel());
            finalGrade.setPassed(item.getPassed());
            finalGrade.setPublished(true);
            finalGrade.setCreatedAt(LocalDateTime.now());
            finalGrade.setUpdatedAt(LocalDateTime.now());
            finalGradeMapper.insert(finalGrade);
            return;
        }

        /*
         * 并发与幂等：
         * final_grade 有唯一索引 uk_course_semester_student。
         * 若历史成绩被重新审核发布，允许覆盖同一课程同一学期同一学生的最终成绩。
         */
        existed.setGradeAuditId(audit.getId());
        existed.setRegularScore(item.getRegularScore());
        existed.setMidtermScore(item.getMidtermScore());
        existed.setFinalScore(item.getFinalScore());
        existed.setTotalScore(item.getTotalScore());
        existed.setGradeLevel(item.getGradeLevel());
        existed.setPassed(item.getPassed());
        existed.setPublished(true);
        existed.setUpdatedAt(LocalDateTime.now());
        finalGradeMapper.updateById(existed);
    }

    private String trimToNull(String value) {
        if (value == null) {
            return null;
        }
        String trimmed = value.trim();
        return trimmed.isEmpty() ? null : trimmed;
    }
}
```
