## `CampusApplicationServiceImpl.java`

```java
package com.example.campusrecruit.service.impl;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.example.campusrecruit.common.exception.BusinessException;
import com.example.campusrecruit.dto.application.OfferReplyCommand;
import com.example.campusrecruit.dto.application.ScreenReviewCommand;
import com.example.campusrecruit.dto.application.SendOfferCommand;
import com.example.campusrecruit.dto.application.SubmitApplicationCommand;
import com.example.campusrecruit.entity.JobApplication;
import com.example.campusrecruit.entity.JobPosition;
import com.example.campusrecruit.entity.Resume;
import com.example.campusrecruit.entity.StudentProfile;
import com.example.campusrecruit.enums.ApplicationStatus;
import com.example.campusrecruit.enums.JobStatus;
import com.example.campusrecruit.mapper.JobApplicationMapper;
import com.example.campusrecruit.mapper.JobPositionMapper;
import com.example.campusrecruit.mapper.ResumeMapper;
import com.example.campusrecruit.mapper.StudentProfileMapper;
import com.example.campusrecruit.service.CampusApplicationService;
import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.Set;

/**
 * 校园招聘投递核心流程：
 * 1. 学生投递岗位
 * 2. 企业 HR 简历初筛
 * 3. 企业发放 Offer
 * 4. 学生确认 Offer 并扣减岗位录用名额
 *
 * 关键点：
 * - 使用状态机限制非法流转
 * - 使用乐观锁 version 防止并发更新覆盖
 * - Offer 接收时使用数据库原子条件更新扣减岗位剩余名额
 * - 所有写操作处于同一事务，任何一步失败自动回滚
 */
@Service
@RequiredArgsConstructor
@Transactional(rollbackFor = Exception.class)
public class CampusApplicationServiceImpl implements CampusApplicationService {

    private final JobApplicationMapper jobApplicationMapper;
    private final JobPositionMapper jobPositionMapper;
    private final ResumeMapper resumeMapper;
    private final StudentProfileMapper studentProfileMapper;
    private final ObjectMapper objectMapper;

    private static final Set<ApplicationStatus> CAN_WITHDRAW_STATUS = Set.of(
            ApplicationStatus.SUBMITTED,
            ApplicationStatus.SCREEN_PASS,
            ApplicationStatus.INTERVIEW_BOOKED,
            ApplicationStatus.OFFER_SENT
    );

    /**
     * 学生投递岗位。
     *
     * 业务复杂点：
     * 1. 岗位必须处于发布状态且未截止
     * 2. 学生只能使用自己的简历投递
     * 3. 同一学生同一岗位只能投递一次
     * 4. 投递时保存简历快照，避免学生后续修改简历影响企业审核记录
     */
    @Override
    public Long submitApplication(Long candidateId, SubmitApplicationCommand command) {
        JobPosition job = jobPositionMapper.selectById(command.getJobId());
        if (job == null) {
            throw new BusinessException("岗位不存在");
        }
        if (job.getStatus() != JobStatus.PUBLISHED) {
            throw new BusinessException("岗位未发布，暂不可投递");
        }
        if (job.getApplyDeadline() != null && job.getApplyDeadline().isBefore(LocalDateTime.now())) {
            throw new BusinessException("岗位投递已截止");
        }

        StudentProfile student = studentProfileMapper.selectOne(
                Wrappers.<StudentProfile>lambdaQuery()
                        .eq(StudentProfile::getUserId, candidateId)
                        .last("limit 1")
        );
        if (student == null) {
            throw new BusinessException("学生档案不存在，请先完善个人信息");
        }

        Resume resume = resumeMapper.selectById(command.getResumeId());
        if (resume == null) {
            throw new BusinessException("简历不存在");
        }
        if (!resume.getCandidateId().equals(candidateId)) {
            throw new BusinessException("无权使用他人的简历投递");
        }

        Long duplicateCount = jobApplicationMapper.selectCount(
                Wrappers.<JobApplication>lambdaQuery()
                        .eq(JobApplication::getCandidateId, candidateId)
                        .eq(JobApplication::getJobId, command.getJobId())
                        .ne(JobApplication::getStatus, ApplicationStatus.WITHDRAWN)
        );
        if (duplicateCount > 0) {
            throw new BusinessException("该岗位已投递，请勿重复投递");
        }

        JobApplication application = new JobApplication();
        application.setCandidateId(candidateId);
        application.setCompanyId(job.getCompanyId());
        application.setJobId(job.getId());
        application.setResumeId(resume.getId());
        application.setStatus(ApplicationStatus.SUBMITTED);
        application.setSubmitTime(LocalDateTime.now());
        application.setVersion(0);

        try {
            application.setResumeSnapshot(objectMapper.writeValueAsString(resume));
        } catch (JsonProcessingException e) {
            throw new BusinessException("简历快照生成失败");
        }

        jobApplicationMapper.insert(application);
        return application.getId();
    }

    /**
     * 学生撤回投递。
     *
     * 状态约束：
     * - 已拒绝、已录用、已接受 Offer 等终态不允许撤回
     * - 使用 version 做乐观锁，避免 HR 审核与学生撤回并发导致状态覆盖
     */
    @Override
    public void withdrawApplication(Long candidateId, Long applicationId) {
        JobApplication application = mustGetApplication(applicationId);

        if (!application.getCandidateId().equals(candidateId)) {
            throw new BusinessException("无权撤回他人的投递");
        }
        if (!CAN_WITHDRAW_STATUS.contains(application.getStatus())) {
            throw new BusinessException("当前状态不允许撤回投递");
        }

        boolean updated = updateApplicationStatus(
                application,
                application.getStatus(),
                ApplicationStatus.WITHDRAWN,
                "学生主动撤回"
        );
        if (!updated) {
            throw new BusinessException("投递状态已变化，请刷新后重试");
        }
    }

    /**
     * 企业 HR 简历初筛。
     *
     * 权限边界：
     * - HR 只能审核自己公司发布岗位下的投递记录
     *
     * 状态机：
     * SUBMITTED -> SCREEN_PASS
     * SUBMITTED -> SCREEN_REJECT
     */
    @Override
    public void screenReview(Long hrUserId, Long applicationId, ScreenReviewCommand command) {
        JobApplication application = mustGetApplication(applicationId);
        JobPosition job = mustGetJob(application.getJobId());

        checkHrPermission(hrUserId, job);

        if (application.getStatus() != ApplicationStatus.SUBMITTED) {
            throw new BusinessException("只有待初筛的投递才能审核");
        }

        ApplicationStatus targetStatus = Boolean.TRUE.equals(command.getPass())
                ? ApplicationStatus.SCREEN_PASS
                : ApplicationStatus.SCREEN_REJECT;

        boolean updated = updateApplicationStatus(
                application,
                ApplicationStatus.SUBMITTED,
                targetStatus,
                command.getReviewRemark()
        );
        if (!updated) {
            throw new BusinessException("投递状态已被其他人处理，请刷新后重试");
        }
    }

    /**
     * HR 发放 Offer。
     *
     * 状态机：
     * INTERVIEW_PASS -> OFFER_SENT
     *
     * 注意：
     * - 此处不扣减岗位录用名额
     * - 只有学生接受 Offer 时才扣减，避免大量 Offer 占用名额
     */
    @Override
    public void sendOffer(Long hrUserId, Long applicationId, SendOfferCommand command) {
        JobApplication application = mustGetApplication(applicationId);
        JobPosition job = mustGetJob(application.getJobId());

        checkHrPermission(hrUserId, job);

        if (application.getStatus() != ApplicationStatus.INTERVIEW_PASS) {
            throw new BusinessException("只有面试通过的学生才能发放 Offer");
        }
        if (command.getOfferExpireTime() == null || command.getOfferExpireTime().isBefore(LocalDateTime.now())) {
            throw new BusinessException("Offer 有效期必须晚于当前时间");
        }

        LambdaUpdateWrapper<JobApplication> wrapper = Wrappers.<JobApplication>lambdaUpdate()
                .set(JobApplication::getStatus, ApplicationStatus.OFFER_SENT)
                .set(JobApplication::getOfferSalary, command.getOfferSalary())
                .set(JobApplication::getOfferExpireTime, command.getOfferExpireTime())
                .set(JobApplication::getReviewRemark, command.getRemark())
                .setSql("version = version + 1")
                .eq(JobApplication::getId, application.getId())
                .eq(JobApplication::getStatus, ApplicationStatus.INTERVIEW_PASS)
                .eq(JobApplication::getVersion, application.getVersion());

        int rows = jobApplicationMapper.update(null, wrapper);
        if (rows != 1) {
            throw new BusinessException("Offer 发放失败，投递状态已变化");
        }
    }

    /**
     * 学生回复 Offer。
     *
     * 状态机：
     * OFFER_SENT -> OFFER_ACCEPTED
     * OFFER_SENT -> OFFER_REJECTED
     *
     * 并发控制：
     * - 多名学生同时接受同一岗位 Offer 时，通过 SQL 原子扣减 remainingQuota
     * - 条件 remaining_quota > 0 保证不会出现负库存
     * - 若扣减成功但更新投递失败，事务回滚会恢复扣减
     */
    @Override
    public void replyOffer(Long candidateId, Long applicationId, OfferReplyCommand command) {
        JobApplication application = mustGetApplication(applicationId);

        if (!application.getCandidateId().equals(candidateId)) {
            throw new BusinessException("无权回复他人的 Offer");
        }
        if (application.getStatus() != ApplicationStatus.OFFER_SENT) {
            throw new BusinessException("当前投递状态无法回复 Offer");
        }
        if (application.getOfferExpireTime() != null && application.getOfferExpireTime().isBefore(LocalDateTime.now())) {
            throw new BusinessException("Offer 已过期");
        }

        if (Boolean.TRUE.equals(command.getAccept())) {
            acceptOffer(application);
        } else {
            rejectOffer(application, command.getRejectReason());
        }
    }

    private void acceptOffer(JobApplication application) {
        JobPosition job = mustGetJob(application.getJobId());

        LambdaUpdateWrapper<JobPosition> quotaWrapper = Wrappers.<JobPosition>lambdaUpdate()
                .setSql("remaining_quota = remaining_quota - 1")
                .setSql("version = version + 1")
                .eq(JobPosition::getId, job.getId())
                .eq(JobPosition::getStatus, JobStatus.PUBLISHED)
                .gt(JobPosition::getRemainingQuota, 0);

        int quotaRows = jobPositionMapper.update(null, quotaWrapper);
        if (quotaRows != 1) {
            throw new BusinessException("岗位录用名额已满，无法接受 Offer");
        }

        boolean updated = updateApplicationStatus(
                application,
                ApplicationStatus.OFFER_SENT,
                ApplicationStatus.OFFER_ACCEPTED,
                "学生接受 Offer"
        );
        if (!updated) {
            throw new BusinessException("Offer 状态已变化，请刷新后重试");
        }
    }

    private void rejectOffer(JobApplication application, String reason) {
        boolean updated = updateApplicationStatus(
                application,
                ApplicationStatus.OFFER_SENT,
                ApplicationStatus.OFFER_REJECTED,
                reason == null ? "学生拒绝 Offer" : reason
        );
        if (!updated) {
            throw new BusinessException("Offer 状态已变化，请刷新后重试");
        }
    }

    private boolean updateApplicationStatus(
            JobApplication application,
            ApplicationStatus expectStatus,
            ApplicationStatus targetStatus,
            String remark
    ) {
        LambdaUpdateWrapper<JobApplication> wrapper = Wrappers.<JobApplication>lambdaUpdate()
                .set(JobApplication::getStatus, targetStatus)
                .set(JobApplication::getReviewRemark, remark)
                .set(JobApplication::getUpdateTime, LocalDateTime.now())
                .setSql("version = version + 1")
                .eq(JobApplication::getId, application.getId())
                .eq(JobApplication::getStatus, expectStatus)
                .eq(JobApplication::getVersion, application.getVersion());

        return jobApplicationMapper.update(null, wrapper) == 1;
    }

    private JobApplication mustGetApplication(Long applicationId) {
        JobApplication application = jobApplicationMapper.selectById(applicationId);
        if (application == null) {
            throw new BusinessException("投递记录不存在");
        }
        return application;
    }

    private JobPosition mustGetJob(Long jobId) {
        JobPosition job = jobPositionMapper.selectById(jobId);
        if (job == null) {
            throw new BusinessException("岗位不存在");
        }
        return job;
    }

    private void checkHrPermission(Long hrUserId, JobPosition job) {
        if (!job.getHrUserId().equals(hrUserId)) {
            throw new BusinessException("无权操作非本人负责的岗位");
        }
    }
}
```

---

## `InterviewBookingServiceImpl.java`

```java
package com.example.campusrecruit.service.impl;

import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.example.campusrecruit.common.exception.BusinessException;
import com.example.campusrecruit.dto.interview.BookInterviewCommand;
import com.example.campusrecruit.dto.interview.SubmitExamCommand;
import com.example.campusrecruit.dto.interview.SubmitExamCommand.AnswerItem;
import com.example.campusrecruit.entity.ExamAnswer;
import com.example.campusrecruit.entity.ExamQuestion;
import com.example.campusrecruit.entity.InterviewBooking;
import com.example.campusrecruit.entity.InterviewSlot;
import com.example.campusrecruit.entity.JobApplication;
import com.example.campusrecruit.entity.JobPosition;
import com.example.campusrecruit.enums.ApplicationStatus;
import com.example.campusrecruit.enums.BookingStatus;
import com.example.campusrecruit.enums.QuestionType;
import com.example.campusrecruit.enums.SlotStatus;
import com.example.campusrecruit.mapper.ExamAnswerMapper;
import com.example.campusrecruit.mapper.ExamQuestionMapper;
import com.example.campusrecruit.mapper.InterviewBookingMapper;
import com.example.campusrecruit.mapper.InterviewSlotMapper;
import com.example.campusrecruit.mapper.JobApplicationMapper;
import com.example.campusrecruit.mapper.JobPositionMapper;
import com.example.campusrecruit.service.InterviewBookingService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.*;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * 面试预约与笔试交卷核心流程：
 * 1. 学生预约面试场次
 * 2. 学生/HR 取消预约
 * 3. HR 面试签到
 * 4. 学生提交笔试答案并自动计分
 *
 * 关键点：
 * - 面试场次容量使用数据库原子更新防止超卖
 * - 面试时间段冲突校验，防止同一学生重复占用时间
 * - 预约状态与投递状态双状态机联动
 * - 笔试交卷幂等控制，防止重复提交刷分
 */
@Service
@RequiredArgsConstructor
@Transactional(rollbackFor = Exception.class)
public class InterviewBookingServiceImpl implements InterviewBookingService {

    private final InterviewBookingMapper interviewBookingMapper;
    private final InterviewSlotMapper interviewSlotMapper;
    private final JobApplicationMapper jobApplicationMapper;
    private final JobPositionMapper jobPositionMapper;
    private final ExamQuestionMapper examQuestionMapper;
    private final ExamAnswerMapper examAnswerMapper;

    private static final Set<BookingStatus> ACTIVE_BOOKING_STATUS = Set.of(
            BookingStatus.BOOKED,
            BookingStatus.CHECKED_IN
    );

    /**
     * 学生预约面试。
     *
     * 业务规则：
     * 1. 只有初筛通过的投递才能预约
     * 2. 只能预约该岗位所属公司的面试场次
     * 3. 同一学生同一时间段不能存在其他有效预约
     * 4. 场次名额使用 booked_count < capacity 条件更新，避免并发超额预约
     */
    @Override
    public Long bookInterview(Long candidateId, BookInterviewCommand command) {
        JobApplication application = mustGetApplication(command.getApplicationId());
        if (!application.getCandidateId().equals(candidateId)) {
            throw new BusinessException("无权预约他人的投递记录");
        }
        if (application.getStatus() != ApplicationStatus.SCREEN_PASS) {
            throw new BusinessException("只有初筛通过后才能预约面试");
        }

        InterviewSlot slot = interviewSlotMapper.selectById(command.getSlotId());
        if (slot == null) {
            throw new BusinessException("面试场次不存在");
        }
        if (slot.getStatus() != SlotStatus.OPEN) {
            throw new BusinessException("面试场次未开放预约");
        }
        if (!slot.getCompanyId().equals(application.getCompanyId())) {
            throw new BusinessException("不能预约非投递企业的面试场次");
        }
        if (slot.getStartTime().isBefore(LocalDateTime.now())) {
            throw new BusinessException("面试场次已开始，不能预约");
        }

        assertNoTimeConflict(candidateId, slot.getStartTime(), slot.getEndTime());

        LambdaUpdateWrapper<InterviewSlot> slotWrapper = Wrappers.<InterviewSlot>lambdaUpdate()
                .setSql("booked_count = booked_count + 1")
                .setSql("version = version + 1")
                .eq(InterviewSlot::getId, slot.getId())
                .eq(InterviewSlot::getStatus, SlotStatus.OPEN)
                .eq(InterviewSlot::getVersion, slot.getVersion())
                .lt(InterviewSlot::getBookedCount, slot.getCapacity());

        int slotRows = interviewSlotMapper.update(null, slotWrapper);
        if (slotRows != 1) {
            throw new BusinessException("面试场次名额已满，请选择其他时间");
        }

        InterviewBooking booking = new InterviewBooking();
        booking.setApplicationId(application.getId());
        booking.setCandidateId(candidateId);
        booking.setCompanyId(application.getCompanyId());
        booking.setSlotId(slot.getId());
        booking.setStartTime(slot.getStartTime());
        booking.setEndTime(slot.getEndTime());
        booking.setStatus(BookingStatus.BOOKED);
        booking.setWrittenSubmitted(false);
        booking.setVersion(0);
        interviewBookingMapper.insert(booking);

        boolean appUpdated = updateApplicationStatus(
                application,
                ApplicationStatus.SCREEN_PASS,
                ApplicationStatus.INTERVIEW_BOOKED,
                "学生已预约面试"
        );
        if (!appUpdated) {
            throw new BusinessException("投递状态已变化，预约失败");
        }

        return booking.getId();
    }

    /**
     * 取消预约。
     *
     * 取消规则：
     * - 学生只能取消自己的预约
     * - 距面试开始不足 12 小时不允许学生主动取消
     * - 取消成功后释放场次容量，并将投递状态回退到 SCREEN_PASS
     */
    @Override
    public void cancelByCandidate(Long candidateId, Long bookingId) {
        InterviewBooking booking = mustGetBooking(bookingId);
        if (!booking.getCandidateId().equals(candidateId)) {
            throw new BusinessException("无权取消他人的面试预约");
        }
        if (booking.getStatus() != BookingStatus.BOOKED) {
            throw new BusinessException("当前预约状态不允许取消");
        }
        if (booking.getStartTime().minusHours(12).isBefore(LocalDateTime.now())) {
            throw new BusinessException("距面试开始不足 12 小时，不允许主动取消");
        }

        cancelBookingAndReleaseSlot(booking, "学生取消面试预约");
    }

    /**
     * HR 取消预约。
     *
     * 权限边界：
     * - HR 只能取消自己负责岗位公司的预约
     */
    @Override
    public void cancelByHr(Long hrUserId, Long bookingId, String reason) {
        InterviewBooking booking = mustGetBooking(bookingId);
        JobApplication application = mustGetApplication(booking.getApplicationId());
        JobPosition job = mustGetJob(application.getJobId());

        if (!job.getHrUserId().equals(hrUserId)) {
            throw new BusinessException("无权取消非本人负责岗位的面试");
        }
        if (!ACTIVE_BOOKING_STATUS.contains(booking.getStatus())) {
            throw new BusinessException("当前预约状态不允许取消");
        }

        cancelBookingAndReleaseSlot(booking, reason == null ? "HR 取消面试预约" : reason);
    }

    /**
     * HR 面试签到。
     *
     * 状态机：
     * BOOKED -> CHECKED_IN
     *
     * 时间窗口：
     * - 面试开始前 30 分钟至面试结束前允许签到
     */
    @Override
    public void checkIn(Long hrUserId, Long bookingId) {
        InterviewBooking booking = mustGetBooking(bookingId);
        JobApplication application = mustGetApplication(booking.getApplicationId());
        JobPosition job = mustGetJob(application.getJobId());

        if (!job.getHrUserId().equals(hrUserId)) {
            throw new BusinessException("无权操作非本人负责岗位的面试");
        }
        if (booking.getStatus() != BookingStatus.BOOKED) {
            throw new BusinessException("只有已预约状态才能签到");
        }

        LocalDateTime now = LocalDateTime.now();
        if (now.isBefore(booking.getStartTime().minusMinutes(30))) {
            throw new BusinessException("未到签到时间");
        }
        if (now.isAfter(booking.getEndTime())) {
            throw new BusinessException("面试已结束，无法签到");
        }

        LambdaUpdateWrapper<InterviewBooking> wrapper = Wrappers.<InterviewBooking>lambdaUpdate()
                .set(InterviewBooking::getStatus, BookingStatus.CHECKED_IN)
                .set(InterviewBooking::getCheckInTime, now)
                .setSql("version = version + 1")
                .eq(InterviewBooking::getId, booking.getId())
                .eq(InterviewBooking::getStatus, BookingStatus.BOOKED)
                .eq(InterviewBooking::getVersion, booking.getVersion());

        int rows = interviewBookingMapper.update(null, wrapper);
        if (rows != 1) {
            throw new BusinessException("签到失败，预约状态已变化");
        }
    }

    /**
     * 学生提交笔试答案并自动计分。
     *
     * 计分规则：
     * - 单选、多选、判断题按标准答案自动计分
     * - 主观题不自动得分，可后续由 HR 人工评分扩展
     *
     * 幂等控制：
     * - writtenSubmitted = false 才允许提交
     * - 使用 version 防止并发重复提交
     */
    @Override
    public BigDecimal submitWrittenExam(Long candidateId, Long bookingId, SubmitExamCommand command) {
        InterviewBooking booking = mustGetBooking(bookingId);
        if (!booking.getCandidateId().equals(candidateId)) {
            throw new BusinessException("无权提交他人的笔试");
        }
        if (!ACTIVE_BOOKING_STATUS.contains(booking.getStatus())) {
            throw new BusinessException("当前预约状态不允许交卷");
        }
        if (Boolean.TRUE.equals(booking.getWrittenSubmitted())) {
            throw new BusinessException("笔试已提交，请勿重复交卷");
        }

        InterviewSlot slot = interviewSlotMapper.selectById(booking.getSlotId());
        if (slot == null) {
            throw new BusinessException("面试场次不存在");
        }
        if (!Boolean.TRUE.equals(slot.getWrittenExamEnabled())) {
            throw new BusinessException("该场次未开启笔试");
        }

        LocalDateTime now = LocalDateTime.now();
        if (now.isBefore(booking.getStartTime())) {
            throw new BusinessException("笔试尚未开始");
        }
        if (now.isAfter(booking.getEndTime().plusMinutes(slot.getSubmitGraceMinutes()))) {
            throw new BusinessException("已超过交卷时间");
        }

        List<ExamQuestion> questions = examQuestionMapper.selectList(
                Wrappers.<ExamQuestion>lambdaQuery()
                        .eq(ExamQuestion::getPaperId, slot.getExamPaperId())
                        .eq(ExamQuestion::getEnabled, true)
        );
        if (questions.isEmpty()) {
            throw new BusinessException("试卷题目为空，无法交卷");
        }

        Map<Long, ExamQuestion> questionMap = questions.stream()
                .collect(Collectors.toMap(ExamQuestion::getId, Function.identity()));

        Map<Long, String> answerMap = command.getAnswers() == null
                ? Collections.emptyMap()
                : command.getAnswers().stream()
                .collect(Collectors.toMap(
                        AnswerItem::getQuestionId,
                        AnswerItem::getAnswerContent,
                        (oldValue, newValue) -> newValue
                ));

        BigDecimal totalScore = BigDecimal.ZERO;
        List<ExamAnswer> answerEntities = new ArrayList<>();

        for (ExamQuestion question : questions) {
            String studentAnswer = normalizeAnswer(answerMap.get(question.getId()));
            BigDecimal questionScore = calculateQuestionScore(question, studentAnswer);
            totalScore = totalScore.add(questionScore);

            ExamAnswer answer = new ExamAnswer();
            answer.setBookingId(booking.getId());
            answer.setCandidateId(candidateId);
            answer.setQuestionId(question.getId());
            answer.setAnswerContent(studentAnswer);
            answer.setScore(questionScore);
            answer.setCorrect(questionScore.compareTo(BigDecimal.ZERO) > 0);
            answerEntities.add(answer);
        }

        for (ExamAnswer answer : answerEntities) {
            examAnswerMapper.insert(answer);
        }

        BookingStatus finalBookingStatus = BookingStatus.FINISHED;
        ApplicationStatus finalApplicationStatus =
                totalScore.compareTo(slot.getPassScore()) >= 0
                        ? ApplicationStatus.INTERVIEW_PASS
                        : ApplicationStatus.INTERVIEW_FAIL;

        LambdaUpdateWrapper<InterviewBooking> bookingWrapper = Wrappers.<InterviewBooking>lambdaUpdate()
                .set(InterviewBooking::getStatus, finalBookingStatus)
                .set(InterviewBooking::getWrittenSubmitted, true)
                .set(InterviewBooking::getWrittenScore, totalScore)
                .set(InterviewBooking::getSubmitTime, now)
                .setSql("version = version + 1")
                .eq(InterviewBooking::getId, booking.getId())
                .eq(InterviewBooking::getWrittenSubmitted, false)
                .eq(InterviewBooking::getVersion, booking.getVersion())
                .in(InterviewBooking::getStatus, BookingStatus.BOOKED, BookingStatus.CHECKED_IN);

        int bookingRows = interviewBookingMapper.update(null, bookingWrapper);
        if (bookingRows != 1) {
            throw new BusinessException("交卷失败，请勿重复提交");
        }

        JobApplication application = mustGetApplication(booking.getApplicationId());
        boolean appUpdated = updateApplicationStatus(
                application,
                ApplicationStatus.INTERVIEW_BOOKED,
                finalApplicationStatus,
                totalScore.compareTo(slot.getPassScore()) >= 0
                        ? "笔试通过，得分：" + totalScore
                        : "笔试未通过，得分：" + totalScore
        );
        if (!appUpdated) {
            throw new BusinessException("投递状态已变化，笔试结果写入失败");
        }

        return totalScore;
    }

    private void cancelBookingAndReleaseSlot(InterviewBooking booking, String reason) {
        LambdaUpdateWrapper<InterviewBooking> bookingWrapper = Wrappers.<InterviewBooking>lambdaUpdate()
                .set(InterviewBooking::getStatus, BookingStatus.CANCELED)
                .set(InterviewBooking::getCancelReason, reason)
                .set(InterviewBooking::getCancelTime, LocalDateTime.now())
                .setSql("version = version + 1")
                .eq(InterviewBooking::getId, booking.getId())
                .eq(InterviewBooking::getVersion, booking.getVersion())
                .in(InterviewBooking::getStatus, BookingStatus.BOOKED, BookingStatus.CHECKED_IN);

        int bookingRows = interviewBookingMapper.update(null, bookingWrapper);
        if (bookingRows != 1) {
            throw new BusinessException("取消失败，预约状态已变化");
        }

        LambdaUpdateWrapper<InterviewSlot> slotWrapper = Wrappers.<InterviewSlot>lambdaUpdate()
                .setSql("booked_count = booked_count - 1")
                .setSql("version = version + 1")
                .eq(InterviewSlot::getId, booking.getSlotId())
                .gt(InterviewSlot::getBookedCount, 0);

        int slotRows = interviewSlotMapper.update(null, slotWrapper);
        if (slotRows != 1) {
            throw new BusinessException("释放面试场次名额失败");
        }

        JobApplication application = mustGetApplication(booking.getApplicationId());
        updateApplicationStatus(
                application,
                ApplicationStatus.INTERVIEW_BOOKED,
                ApplicationStatus.SCREEN_PASS,
                reason
        );
    }

    private void assertNoTimeConflict(Long candidateId, LocalDateTime startTime, LocalDateTime endTime) {
        Long count = interviewBookingMapper.selectCount(
                Wrappers.<InterviewBooking>lambdaQuery()
                        .eq(InterviewBooking::getCandidateId, candidateId)
                        .in(InterviewBooking::getStatus, BookingStatus.BOOKED, BookingStatus.CHECKED_IN)
                        // 时间段相交判断：已有开始 < 新结束 && 已有结束 > 新开始
                        .lt(InterviewBooking::getStartTime, endTime)
                        .gt(InterviewBooking::getEndTime, startTime)
        );

        if (count > 0) {
            throw new BusinessException("该时间段已存在其他面试预约，请更换时间");
        }
    }

    private BigDecimal calculateQuestionScore(ExamQuestion question, String studentAnswer) {
        if (studentAnswer == null || studentAnswer.isBlank()) {
            return BigDecimal.ZERO;
        }

        if (question.getType() == QuestionType.SUBJECTIVE) {
            return BigDecimal.ZERO;
        }

        String standardAnswer = normalizeAnswer(question.getStandardAnswer());

        if (question.getType() == QuestionType.MULTIPLE_CHOICE) {
            Set<String> standardSet = splitAnswerToSet(standardAnswer);
            Set<String> studentSet = splitAnswerToSet(studentAnswer);
            return standardSet.equals(studentSet) ? question.getScore() : BigDecimal.ZERO;
        }

        return Objects.equals(standardAnswer, studentAnswer)
                ? question.getScore()
                : BigDecimal.ZERO;
    }

    private Set<String> splitAnswerToSet(String answer) {
        if (answer == null || answer.isBlank()) {
            return Collections.emptySet();
        }
        return Arrays.stream(answer.split(","))
                .map(String::trim)
                .filter(s -> !s.isBlank())
                .collect(Collectors.toCollection(TreeSet::new));
    }

    private String normalizeAnswer(String answer) {
        if (answer == null) {
            return "";
        }
        return answer.trim().replace("，", ",").toUpperCase(Locale.ROOT);
    }

    private boolean updateApplicationStatus(
            JobApplication application,
            ApplicationStatus expectStatus,
            ApplicationStatus targetStatus,
            String remark
    ) {
        LambdaUpdateWrapper<JobApplication> wrapper = Wrappers.<JobApplication>lambdaUpdate()
                .set(JobApplication::getStatus, targetStatus)
                .set(JobApplication::getReviewRemark, remark)
                .set(JobApplication::getUpdateTime, LocalDateTime.now())
                .setSql("version = version + 1")
                .eq(JobApplication::getId, application.getId())
                .eq(JobApplication::getStatus, expectStatus)
                .eq(JobApplication::getVersion, application.getVersion());

        return jobApplicationMapper.update(null, wrapper) == 1;
    }

    private InterviewBooking mustGetBooking(Long bookingId) {
        InterviewBooking booking = interviewBookingMapper.selectById(bookingId);
        if (booking == null) {
            throw new BusinessException("面试预约不存在");
        }
        return booking;
    }

    private JobApplication mustGetApplication(Long applicationId) {
        JobApplication application = jobApplicationMapper.selectById(applicationId);
        if (application == null) {
            throw new BusinessException("投递记录不存在");
        }
        return application;
    }

    private JobPosition mustGetJob(Long jobId) {
        JobPosition job = jobPositionMapper.selectById(jobId);
        if (job == null) {
            throw new BusinessException("岗位不存在");
        }
        return job;
    }
}
```
