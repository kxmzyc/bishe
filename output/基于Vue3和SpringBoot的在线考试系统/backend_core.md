## 1. `ExamPublishServiceImpl.java`

```java
package com.example.exam.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.example.exam.common.exception.BizException;
import com.example.exam.domain.dto.ExamApproveDTO;
import com.example.exam.domain.dto.ExamRejectDTO;
import com.example.exam.domain.dto.ExamSubmitReviewDTO;
import com.example.exam.domain.entity.Exam;
import com.example.exam.domain.entity.ExamPublishAudit;
import com.example.exam.domain.enums.ExamAuditAction;
import com.example.exam.domain.enums.ExamAuditStatus;
import com.example.exam.domain.enums.ExamStatus;
import com.example.exam.mapper.ExamMapper;
import com.example.exam.mapper.ExamPublishAuditMapper;
import com.example.exam.mapper.ExamQuestionMapper;
import com.example.exam.security.LoginUser;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.Objects;

/**
 * 考试发布与审核核心业务。
 *
 * 复杂点：
 * 1. 考试状态机：DRAFT -> REVIEWING -> PUBLISHED / REJECTED
 * 2. 审核权限边界：教师只能提交自己创建的考试，管理员/教务才能审核
 * 3. 发布冲突校验：同一班级同一时间段不能存在重叠考试
 * 4. 并发控制：审核发布时使用“状态 + 版本号”的乐观锁条件更新，防止重复审核
 */
@Service
@RequiredArgsConstructor
@Transactional(rollbackFor = Exception.class)
public class ExamPublishServiceImpl implements ExamPublishService {

    private final ExamMapper examMapper;
    private final ExamQuestionMapper examQuestionMapper;
    private final ExamPublishAuditMapper examPublishAuditMapper;

    /**
     * 教师提交考试审核。
     */
    @Override
    public Long submitForReview(ExamSubmitReviewDTO dto) {
        Long currentUserId = currentUserId();

        Exam exam = examMapper.selectById(dto.getExamId());
        if (exam == null) {
            throw new BizException("考试不存在");
        }

        // 权限边界：教师只能提交自己创建的考试
        if (!Objects.equals(exam.getCreatedBy(), currentUserId)) {
            throw new BizException("无权提交非本人创建的考试");
        }

        // 状态机校验：只有草稿或被驳回的考试可以再次提交审核
        if (!ExamStatus.DRAFT.equals(exam.getStatus())
                && !ExamStatus.REJECTED.equals(exam.getStatus())) {
            throw new BizException("当前考试状态不允许提交审核");
        }

        if (exam.getStartTime() == null || exam.getEndTime() == null) {
            throw new BizException("考试开始时间和结束时间不能为空");
        }

        if (!exam.getStartTime().isBefore(exam.getEndTime())) {
            throw new BizException("考试开始时间必须早于结束时间");
        }

        if (exam.getStartTime().isBefore(LocalDateTime.now().plusMinutes(10))) {
            throw new BizException("考试开始时间至少需要晚于当前时间10分钟，便于审核与学生准备");
        }

        if (exam.getTargetClassId() == null) {
            throw new BizException("考试必须指定目标班级");
        }

        // 试卷完整性校验：没有题目的考试不允许提交审核
        Long questionCount = examQuestionMapper.selectCount(
                new LambdaQueryWrapper<com.example.exam.domain.entity.ExamQuestion>()
                        .eq(com.example.exam.domain.entity.ExamQuestion::getExamId, exam.getId())
        );

        if (questionCount == null || questionCount <= 0) {
            throw new BizException("考试尚未配置题目，不能提交审核");
        }

        // 提交审核阶段也提前做一次冲突校验，避免无效审核
        assertNoTimeConflict(
                exam.getId(),
                exam.getTargetClassId(),
                exam.getStartTime(),
                exam.getEndTime()
        );

        int updated = examMapper.update(null,
                new LambdaUpdateWrapper<Exam>()
                        .eq(Exam::getId, exam.getId())
                        .eq(Exam::getStatus, exam.getStatus())
                        .eq(Exam::getVersion, exam.getVersion())
                        .set(Exam::getStatus, ExamStatus.REVIEWING)
                        .set(Exam::getUpdatedBy, currentUserId)
                        .set(Exam::getUpdatedTime, LocalDateTime.now())
                        .set(Exam::getVersion, exam.getVersion() + 1)
        );

        if (updated != 1) {
            throw new BizException("考试状态已被其他人修改，请刷新后重试");
        }

        ExamPublishAudit audit = new ExamPublishAudit();
        audit.setExamId(exam.getId());
        audit.setAction(ExamAuditAction.SUBMIT);
        audit.setStatus(ExamAuditStatus.PENDING);
        audit.setOperatorId(currentUserId);
        audit.setRemark(dto.getRemark());
        audit.setCreateTime(LocalDateTime.now());
        examPublishAuditMapper.insert(audit);

        return audit.getId();
    }

    /**
     * 审核通过并发布考试。
     */
    @Override
    public void approveAndPublish(ExamApproveDTO dto) {
        requireReviewer();

        Long reviewerId = currentUserId();

        Exam exam = examMapper.selectById(dto.getExamId());
        if (exam == null) {
            throw new BizException("考试不存在");
        }

        if (!ExamStatus.REVIEWING.equals(exam.getStatus())) {
            throw new BizException("只有审核中的考试才能发布");
        }

        if (exam.getStartTime().isBefore(LocalDateTime.now())) {
            throw new BizException("考试开始时间已过，不能发布");
        }

        // 发布前再次校验冲突，防止审核期间其他考试被发布
        assertNoTimeConflict(
                exam.getId(),
                exam.getTargetClassId(),
                exam.getStartTime(),
                exam.getEndTime()
        );

        /*
         * 并发控制：
         * 两个审核人同时点击“通过”时，只有一个线程能把 REVIEWING -> PUBLISHED。
         * 条件中带 status + version，避免重复发布、重复扣减资源、重复通知学生。
         */
        int updated = examMapper.update(null,
                new LambdaUpdateWrapper<Exam>()
                        .eq(Exam::getId, exam.getId())
                        .eq(Exam::getStatus, ExamStatus.REVIEWING)
                        .eq(Exam::getVersion, exam.getVersion())
                        .set(Exam::getStatus, ExamStatus.PUBLISHED)
                        .set(Exam::getPublishedBy, reviewerId)
                        .set(Exam::getPublishedTime, LocalDateTime.now())
                        .set(Exam::getUpdatedBy, reviewerId)
                        .set(Exam::getUpdatedTime, LocalDateTime.now())
                        .set(Exam::getVersion, exam.getVersion() + 1)
        );

        if (updated != 1) {
            throw new BizException("考试已被其他审核人处理，请刷新后查看最新状态");
        }

        ExamPublishAudit audit = new ExamPublishAudit();
        audit.setExamId(exam.getId());
        audit.setAction(ExamAuditAction.APPROVE);
        audit.setStatus(ExamAuditStatus.PASSED);
        audit.setOperatorId(reviewerId);
        audit.setRemark(dto.getRemark());
        audit.setCreateTime(LocalDateTime.now());
        examPublishAuditMapper.insert(audit);
    }

    /**
     * 审核驳回。
     */
    @Override
    public void reject(ExamRejectDTO dto) {
        requireReviewer();

        if (dto.getReason() == null || dto.getReason().trim().length() < 5) {
            throw new BizException("驳回原因不能少于5个字符");
        }

        Long reviewerId = currentUserId();

        Exam exam = examMapper.selectById(dto.getExamId());
        if (exam == null) {
            throw new BizException("考试不存在");
        }

        if (!ExamStatus.REVIEWING.equals(exam.getStatus())) {
            throw new BizException("只有审核中的考试才能被驳回");
        }

        int updated = examMapper.update(null,
                new LambdaUpdateWrapper<Exam>()
                        .eq(Exam::getId, exam.getId())
                        .eq(Exam::getStatus, ExamStatus.REVIEWING)
                        .eq(Exam::getVersion, exam.getVersion())
                        .set(Exam::getStatus, ExamStatus.REJECTED)
                        .set(Exam::getUpdatedBy, reviewerId)
                        .set(Exam::getUpdatedTime, LocalDateTime.now())
                        .set(Exam::getVersion, exam.getVersion() + 1)
        );

        if (updated != 1) {
            throw new BizException("考试审核状态已变化，请刷新后重试");
        }

        ExamPublishAudit audit = new ExamPublishAudit();
        audit.setExamId(exam.getId());
        audit.setAction(ExamAuditAction.REJECT);
        audit.setStatus(ExamAuditStatus.REJECTED);
        audit.setOperatorId(reviewerId);
        audit.setRemark(dto.getReason());
        audit.setCreateTime(LocalDateTime.now());
        examPublishAuditMapper.insert(audit);
    }

    /**
     * 校验同一班级考试时间是否冲突。
     *
     * 时间重叠判断：
     * existing.start < new.end && existing.end > new.start
     */
    private void assertNoTimeConflict(
            Long currentExamId,
            Long targetClassId,
            LocalDateTime startTime,
            LocalDateTime endTime
    ) {
        Long conflictCount = examMapper.selectCount(
                new LambdaQueryWrapper<Exam>()
                        .ne(Exam::getId, currentExamId)
                        .eq(Exam::getTargetClassId, targetClassId)
                        .in(Exam::getStatus, ExamStatus.REVIEWING, ExamStatus.PUBLISHED)
                        .lt(Exam::getStartTime, endTime)
                        .gt(Exam::getEndTime, startTime)
        );

        if (conflictCount != null && conflictCount > 0) {
            throw new BizException("该班级在当前时间段已存在考试安排，不能重复发布");
        }
    }

    private void requireReviewer() {
        LoginUser loginUser = currentLoginUser();

        boolean allowed = loginUser.hasRole("ROLE_ADMIN")
                || loginUser.hasRole("ROLE_TEACHING_ADMIN")
                || loginUser.hasPermission("exam:publish:audit");

        if (!allowed) {
            throw new BizException("无考试审核权限");
        }
    }

    private Long currentUserId() {
        return currentLoginUser().getUserId();
    }

    private LoginUser currentLoginUser() {
        Object principal = SecurityContextHolder.getContext()
                .getAuthentication()
                .getPrincipal();

        if (!(principal instanceof LoginUser loginUser)) {
            throw new BizException("登录状态已失效，请重新登录");
        }

        return loginUser;
    }
}
```

---

## 2. `ExamAttemptServiceImpl.java`

```java
package com.example.exam.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.example.exam.common.exception.BizException;
import com.example.exam.domain.dto.ExamAnswerSubmitDTO;
import com.example.exam.domain.dto.ExamStartDTO;
import com.example.exam.domain.dto.ExamSubmitDTO;
import com.example.exam.domain.dto.ExamSubmitResultDTO;
import com.example.exam.domain.entity.Exam;
import com.example.exam.domain.entity.ExamAttempt;
import com.example.exam.domain.entity.ExamAttemptAnswer;
import com.example.exam.domain.entity.ExamQuestion;
import com.example.exam.domain.entity.Question;
import com.example.exam.domain.enums.AttemptStatus;
import com.example.exam.domain.enums.ExamStatus;
import com.example.exam.domain.enums.QuestionType;
import com.example.exam.mapper.ExamAttemptAnswerMapper;
import com.example.exam.mapper.ExamAttemptMapper;
import com.example.exam.mapper.ExamMapper;
import com.example.exam.mapper.ExamQuestionMapper;
import com.example.exam.mapper.QuestionMapper;
import com.example.exam.mapper.StudentClassMapper;
import com.example.exam.security.LoginUser;
import lombok.RequiredArgsConstructor;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.time.Duration;
import java.time.LocalDateTime;
import java.util.*;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * 学生考试作答核心业务。
 *
 * 复杂点：
 * 1. 开考权限边界：学生只能参加自己班级已发布考试
 * 2. 考位库存扣减：remainingSeat 防止超过考试容量
 * 3. 重复开考幂等：依赖 exam_id + student_id 唯一索引
 * 4. 交卷状态机：RUNNING -> SUBMITTING -> SUBMITTED / WAITING_MANUAL_REVIEW
 * 5. 并发控制：状态条件更新抢占交卷权，避免重复计分
 * 6. 自动评分：客观题自动判分，主观题进入人工阅卷
 */
@Service
@RequiredArgsConstructor
@Transactional(rollbackFor = Exception.class)
public class ExamAttemptServiceImpl implements ExamAttemptService {

    private final ExamMapper examMapper;
    private final ExamQuestionMapper examQuestionMapper;
    private final QuestionMapper questionMapper;
    private final ExamAttemptMapper examAttemptMapper;
    private final ExamAttemptAnswerMapper examAttemptAnswerMapper;
    private final StudentClassMapper studentClassMapper;

    /**
     * 学生开始考试。
     */
    @Override
    public Long startExam(ExamStartDTO dto) {
        LoginUser loginUser = currentLoginUser();
        Long studentId = loginUser.getUserId();

        if (!loginUser.hasRole("ROLE_STUDENT")) {
            throw new BizException("只有学生账号可以参加考试");
        }

        Exam exam = examMapper.selectById(dto.getExamId());
        if (exam == null) {
            throw new BizException("考试不存在");
        }

        if (!ExamStatus.PUBLISHED.equals(exam.getStatus())) {
            throw new BizException("考试尚未发布，不能开始");
        }

        LocalDateTime now = LocalDateTime.now();

        if (now.isBefore(exam.getStartTime())) {
            throw new BizException("考试尚未开始");
        }

        if (now.isAfter(exam.getEndTime())) {
            throw new BizException("考试已结束");
        }

        boolean inTargetClass = studentClassMapper.exists(
                new LambdaQueryWrapper<com.example.exam.domain.entity.StudentClass>()
                        .eq(com.example.exam.domain.entity.StudentClass::getStudentId, studentId)
                        .eq(com.example.exam.domain.entity.StudentClass::getClassId, exam.getTargetClassId())
        );

        if (!inTargetClass) {
            throw new BizException("你不属于该考试指定班级，不能参加考试");
        }

        /*
         * 考位库存扣减：
         * remainingSeat 表示本场考试可进入人数。
         * 使用 SQL 条件 remaining_seat > 0 原子扣减，避免高并发下超卖。
         */
        int seatUpdated = examMapper.update(null,
                new LambdaUpdateWrapper<Exam>()
                        .eq(Exam::getId, exam.getId())
                        .eq(Exam::getStatus, ExamStatus.PUBLISHED)
                        .gt(Exam::getRemainingSeat, 0)
                        .setSql("remaining_seat = remaining_seat - 1")
        );

        if (seatUpdated != 1) {
            /*
             * 如果库存扣减失败，先判断是否已经开考。
             * 这样前端重复点击“开始考试”时可以返回已有 attemptId，保证幂等体验。
             */
            ExamAttempt existed = selectAttempt(exam.getId(), studentId);
            if (existed != null) {
                return existed.getId();
            }
            throw new BizException("本场考试人数已满，无法进入");
        }

        ExamAttempt attempt = new ExamAttempt();
        attempt.setExamId(exam.getId());
        attempt.setStudentId(studentId);
        attempt.setStatus(AttemptStatus.RUNNING);
        attempt.setStartTime(now);
        attempt.setDeadlineTime(calculateDeadline(now, exam));
        attempt.setObjectiveScore(BigDecimal.ZERO);
        attempt.setSubjectiveScore(BigDecimal.ZERO);
        attempt.setTotalScore(BigDecimal.ZERO);
        attempt.setCreatedTime(now);
        attempt.setUpdatedTime(now);

        try {
            /*
             * 幂等控制：
             * 数据库必须建立唯一索引 uk_exam_student(exam_id, student_id)。
             * 即使两个请求同时扣减库存，也只有一个 attempt 能插入成功。
             */
            examAttemptMapper.insert(attempt);
        } catch (DuplicateKeyException duplicateKeyException) {
            // 插入失败说明已经开始过考试，需要归还刚刚扣减的考位
            examMapper.update(null,
                    new LambdaUpdateWrapper<Exam>()
                            .eq(Exam::getId, exam.getId())
                            .setSql("remaining_seat = remaining_seat + 1")
            );

            ExamAttempt existed = selectAttempt(exam.getId(), studentId);
            if (existed == null) {
                throw new BizException("考试进入失败，请稍后重试");
            }
            return existed.getId();
        }

        return attempt.getId();
    }

    /**
     * 学生交卷并完成自动计分。
     */
    @Override
    public ExamSubmitResultDTO submitExam(ExamSubmitDTO dto) {
        LoginUser loginUser = currentLoginUser();
        Long studentId = loginUser.getUserId();

        ExamAttempt attempt = examAttemptMapper.selectById(dto.getAttemptId());
        if (attempt == null) {
            throw new BizException("考试记录不存在");
        }

        if (!Objects.equals(attempt.getStudentId(), studentId)) {
            throw new BizException("无权提交他人的考试记录");
        }

        if (!AttemptStatus.RUNNING.equals(attempt.getStatus())) {
            throw new BizException("当前考试记录已提交或正在处理，不能重复交卷");
        }

        Exam exam = examMapper.selectById(attempt.getExamId());
        if (exam == null) {
            throw new BizException("考试不存在");
        }

        LocalDateTime now = LocalDateTime.now();

        if (now.isBefore(attempt.getStartTime())) {
            throw new BizException("考试记录异常：交卷时间早于开考时间");
        }

        /*
         * 允许 2 分钟网络延迟宽限。
         * 如果超过截止时间太久仍提交，则判定为非法提交。
         */
        if (now.isAfter(attempt.getDeadlineTime().plusMinutes(2))) {
            throw new BizException("已超过最晚交卷时间，系统不再接受提交");
        }

        /*
         * 抢占交卷权：
         * RUNNING -> SUBMITTING 成功的线程才允许落答案和计分。
         * 前端重复提交、浏览器刷新、网络重试，都不会导致重复计分。
         */
        int locked = examAttemptMapper.update(null,
                new LambdaUpdateWrapper<ExamAttempt>()
                        .eq(ExamAttempt::getId, attempt.getId())
                        .eq(ExamAttempt::getStudentId, studentId)
                        .eq(ExamAttempt::getStatus, AttemptStatus.RUNNING)
                        .set(ExamAttempt::getStatus, AttemptStatus.SUBMITTING)
                        .set(ExamAttempt::getUpdatedTime, now)
        );

        if (locked != 1) {
            throw new BizException("试卷正在提交或已提交，请勿重复操作");
        }

        List<ExamQuestion> examQuestions = examQuestionMapper.selectList(
                new LambdaQueryWrapper<ExamQuestion>()
                        .eq(ExamQuestion::getExamId, exam.getId())
        );

        if (examQuestions.isEmpty()) {
            throw new BizException("考试题目配置异常，请联系管理员");
        }

        Map<Long, ExamQuestion> examQuestionMap = examQuestions.stream()
                .collect(Collectors.toMap(ExamQuestion::getQuestionId, Function.identity()));

        List<Question> questions = questionMapper.selectBatchIds(examQuestionMap.keySet());

        Map<Long, Question> questionMap = questions.stream()
                .collect(Collectors.toMap(Question::getId, Function.identity()));

        Map<Long, ExamAnswerSubmitDTO> submitAnswerMap = Optional.ofNullable(dto.getAnswers())
                .orElse(Collections.emptyList())
                .stream()
                .collect(Collectors.toMap(
                        ExamAnswerSubmitDTO::getQuestionId,
                        Function.identity(),
                        // 同一道题如果重复提交，保留最后一次答案
                        (oldVal, newVal) -> newVal
                ));

        BigDecimal objectiveScore = BigDecimal.ZERO;
        boolean needManualReview = false;

        List<ExamAttemptAnswer> answerEntities = new ArrayList<>();

        for (ExamQuestion examQuestion : examQuestions) {
            Question question = questionMap.get(examQuestion.getQuestionId());
            if (question == null) {
                throw new BizException("题目配置异常，题目ID：" + examQuestion.getQuestionId());
            }

            ExamAnswerSubmitDTO submitAnswer = submitAnswerMap.get(question.getId());
            String answerContent = submitAnswer == null ? null : normalizeAnswer(submitAnswer.getAnswerContent());

            ExamAttemptAnswer answerEntity = new ExamAttemptAnswer();
            answerEntity.setAttemptId(attempt.getId());
            answerEntity.setExamId(exam.getId());
            answerEntity.setQuestionId(question.getId());
            answerEntity.setQuestionType(question.getType());
            answerEntity.setAnswerContent(answerContent);
            answerEntity.setFullScore(examQuestion.getScore());
            answerEntity.setCreatedTime(now);
            answerEntity.setUpdatedTime(now);

            if (isObjective(question.getType())) {
                BigDecimal score = calculateObjectiveScore(question, examQuestion, answerContent);
                answerEntity.setScore(score);
                answerEntity.setAutoReviewed(true);
                answerEntity.setCorrect(score.compareTo(examQuestion.getScore()) == 0);

                objectiveScore = objectiveScore.add(score);
            } else {
                /*
                 * 主观题不在交卷时直接给分。
                 * 答辩时可说明：教师阅卷服务会读取 WAITING_MANUAL_REVIEW 状态记录。
                 */
                answerEntity.setScore(BigDecimal.ZERO);
                answerEntity.setAutoReviewed(false);
                answerEntity.setCorrect(null);
                needManualReview = true;
            }

            answerEntities.add(answerEntity);
        }

        /*
         * 防止重复答案：
         * 先删除该 attempt 旧答案，再批量插入本次最终答案。
         * 因为前面已把 Attempt 锁定为 SUBMITTING，所以不会与另一个提交线程并发写入。
         */
        examAttemptAnswerMapper.delete(
                new LambdaQueryWrapper<ExamAttemptAnswer>()
                        .eq(ExamAttemptAnswer::getAttemptId, attempt.getId())
        );

        for (ExamAttemptAnswer answerEntity : answerEntities) {
            examAttemptAnswerMapper.insert(answerEntity);
        }

        AttemptStatus finalStatus = needManualReview
                ? AttemptStatus.WAITING_MANUAL_REVIEW
                : AttemptStatus.SUBMITTED;

        BigDecimal totalScore = objectiveScore;

        int finished = examAttemptMapper.update(null,
                new LambdaUpdateWrapper<ExamAttempt>()
                        .eq(ExamAttempt::getId, attempt.getId())
                        .eq(ExamAttempt::getStatus, AttemptStatus.SUBMITTING)
                        .set(ExamAttempt::getStatus, finalStatus)
                        .set(ExamAttempt::getSubmitTime, now)
                        .set(ExamAttempt::getObjectiveScore, objectiveScore)
                        .set(ExamAttempt::getSubjectiveScore, BigDecimal.ZERO)
                        .set(ExamAttempt::getTotalScore, totalScore)
                        .set(ExamAttempt::getDurationSeconds,
                                Duration.between(attempt.getStartTime(), now).getSeconds())
                        .set(ExamAttempt::getUpdatedTime, now)
        );

        if (finished != 1) {
            throw new BizException("交卷状态更新失败，请联系管理员核查");
        }

        ExamSubmitResultDTO result = new ExamSubmitResultDTO();
        result.setAttemptId(attempt.getId());
        result.setExamId(exam.getId());
        result.setStatus(finalStatus);
        result.setObjectiveScore(objectiveScore);
        result.setTotalScore(totalScore);
        result.setNeedManualReview(needManualReview);
        result.setSubmitTime(now);

        return result;
    }

    private LocalDateTime calculateDeadline(LocalDateTime startTime, Exam exam) {
        LocalDateTime durationDeadline = startTime.plusMinutes(exam.getDurationMinutes());

        // 实际截止时间取“考试时长截止”和“考试全局结束时间”二者较早值
        return durationDeadline.isBefore(exam.getEndTime())
                ? durationDeadline
                : exam.getEndTime();
    }

    private ExamAttempt selectAttempt(Long examId, Long studentId) {
        return examAttemptMapper.selectOne(
                new LambdaQueryWrapper<ExamAttempt>()
                        .eq(ExamAttempt::getExamId, examId)
                        .eq(ExamAttempt::getStudentId, studentId)
                        .last("limit 1")
        );
    }

    private boolean isObjective(QuestionType type) {
        return QuestionType.SINGLE_CHOICE.equals(type)
                || QuestionType.MULTIPLE_CHOICE.equals(type)
                || QuestionType.TRUE_FALSE.equals(type);
    }

    private BigDecimal calculateObjectiveScore(
            Question question,
            ExamQuestion examQuestion,
            String answerContent
    ) {
        if (answerContent == null || answerContent.isBlank()) {
            return BigDecimal.ZERO;
        }

        String standardAnswer = normalizeAnswer(question.getStandardAnswer());

        if (QuestionType.MULTIPLE_CHOICE.equals(question.getType())) {
            Set<String> submitted = splitToSortedSet(answerContent);
            Set<String> standard = splitToSortedSet(standardAnswer);

            return submitted.equals(standard)
                    ? examQuestion.getScore()
                    : BigDecimal.ZERO;
        }

        return Objects.equals(answerContent, standardAnswer)
                ? examQuestion.getScore()
                : BigDecimal.ZERO;
    }

    private String normalizeAnswer(String answer) {
        if (answer == null) {
            return null;
        }

        return answer.trim()
                .replace("，", ",")
                .replace("；", ";")
                .replace(" ", "")
                .toUpperCase(Locale.ROOT);
    }

    private Set<String> splitToSortedSet(String answer) {
        if (answer == null || answer.isBlank()) {
            return Collections.emptySet();
        }

        return Arrays.stream(answer.split("[,;]"))
                .filter(item -> item != null && !item.isBlank())
                .map(String::trim)
                .map(item -> item.toUpperCase(Locale.ROOT))
                .collect(Collectors.toCollection(TreeSet::new));
    }

    private LoginUser currentLoginUser() {
        Object principal = SecurityContextHolder.getContext()
                .getAuthentication()
                .getPrincipal();

        if (!(principal instanceof LoginUser loginUser)) {
            throw new BizException("登录状态已失效，请重新登录");
        }

        return loginUser;
    }
}
```
