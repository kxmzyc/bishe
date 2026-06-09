## 1. ClaimApplicationServiceImpl（认领申请 + 审核状态机 + 并发防重复认领）

```java
package com.university.lostfound.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.university.lostfound.common.exception.BusinessException;
import com.university.lostfound.domain.dto.ClaimApplyCommand;
import com.university.lostfound.domain.dto.ClaimReviewCommand;
import com.university.lostfound.domain.entity.ClaimApplication;
import com.university.lostfound.domain.entity.ClaimAuditLog;
import com.university.lostfound.domain.entity.LostItem;
import com.university.lostfound.domain.enums.ClaimAuditAction;
import com.university.lostfound.domain.enums.ClaimStatus;
import com.university.lostfound.domain.enums.LostItemStatus;
import com.university.lostfound.domain.enums.LostItemType;
import com.university.lostfound.domain.security.LoginUser;
import com.university.lostfound.mapper.ClaimApplicationMapper;
import com.university.lostfound.mapper.ClaimAuditLogMapper;
import com.university.lostfound.mapper.LostItemMapper;
import com.university.lostfound.service.ClaimApplicationService;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Objects;

/**
 * 认领申请核心业务：
 * 1. 学生对招领物品发起认领申请
 * 2. 平台管理员审核申请
 * 3. 审核通过后锁定物品归属，拒绝其他并发申请
 * 4. 使用状态机 + 乐观锁避免同一物品被多人认领成功
 */
@Service
@RequiredArgsConstructor
@Transactional
public class ClaimApplicationServiceImpl implements ClaimApplicationService {

    private final LostItemMapper lostItemMapper;
    private final ClaimApplicationMapper claimApplicationMapper;
    private final ClaimAuditLogMapper claimAuditLogMapper;

    /**
     * 发起认领申请。
     *
     * 关键规则：
     * 1. 只有招领类物品 FOUND 才能被认领
     * 2. 物品必须处于 PUBLISHED 状态
     * 3. 发布人不能认领自己发布的物品，避免刷单式闭环
     * 4. 同一用户对同一物品不能重复提交待审核或已通过申请
     * 5. 提交申请时将物品从 PUBLISHED 原子更新为 CLAIMING，避免多人同时抢占
     */
    @Override
    public Long apply(ClaimApplyCommand command) {
        Long currentUserId = currentUserId();
        LocalDateTime now = LocalDateTime.now();

        LostItem item = lostItemMapper.selectById(command.getItemId());
        if (item == null || Boolean.TRUE.equals(item.getDeleted())) {
            throw new BusinessException("物品不存在或已被删除");
        }

        if (item.getType() != LostItemType.FOUND) {
            throw new BusinessException("只有招领物品才能发起认领申请");
        }

        if (item.getStatus() != LostItemStatus.PUBLISHED) {
            throw new BusinessException("当前物品状态不可认领，请刷新后重试");
        }

        if (Objects.equals(item.getPublisherId(), currentUserId)) {
            throw new BusinessException("不能认领自己发布的物品");
        }

        if (item.getExpireTime() != null && item.getExpireTime().isBefore(now)) {
            throw new BusinessException("该招领信息已过期，不能继续认领");
        }

        Long duplicateCount = claimApplicationMapper.selectCount(
                new LambdaQueryWrapper<ClaimApplication>()
                        .eq(ClaimApplication::getItemId, command.getItemId())
                        .eq(ClaimApplication::getApplicantId, currentUserId)
                        .in(
                                ClaimApplication::getStatus,
                                ClaimStatus.PENDING,
                                ClaimStatus.APPROVED
                        )
        );

        if (duplicateCount > 0) {
            throw new BusinessException("你已提交过认领申请，请勿重复提交");
        }

        /*
         * 并发控制点：
         * 通过 item.id + item.status + item.version 做乐观锁更新。
         * 多个用户同时点击认领时，只有一个事务能把 PUBLISHED 改成 CLAIMING。
         */
        int locked = lostItemMapper.update(
                null,
                new LambdaUpdateWrapper<LostItem>()
                        .eq(LostItem::getId, item.getId())
                        .eq(LostItem::getStatus, LostItemStatus.PUBLISHED)
                        .eq(LostItem::getVersion, item.getVersion())
                        .set(LostItem::getStatus, LostItemStatus.CLAIMING)
                        .set(LostItem::getUpdateTime, now)
                        .setSql("version = version + 1")
        );

        if (locked != 1) {
            throw new BusinessException("物品正在被其他用户认领，请刷新后重试");
        }

        ClaimApplication application = new ClaimApplication();
        application.setItemId(item.getId());
        application.setApplicantId(currentUserId);
        application.setApplicantName(command.getApplicantName());
        application.setApplicantPhone(command.getApplicantPhone());
        application.setEvidenceText(command.getEvidenceText());
        application.setEvidenceImages(command.getEvidenceImages());
        application.setStatus(ClaimStatus.PENDING);
        application.setApplyTime(now);
        application.setCreateTime(now);
        application.setUpdateTime(now);
        application.setDeleted(false);

        claimApplicationMapper.insert(application);

        saveAuditLog(
                application.getId(),
                currentUserId,
                ClaimAuditAction.APPLY,
                null,
                ClaimStatus.PENDING,
                "用户提交认领申请"
        );

        return application.getId();
    }

    /**
     * 审核认领申请。
     *
     * 状态机：
     * PENDING -> APPROVED
     * PENDING -> REJECTED
     *
     * 审核通过后：
     * 1. 当前申请变为 APPROVED
     * 2. 物品从 CLAIMING 变为 CLAIMED
     * 3. 同一物品的其他待审核申请全部改为 REJECTED
     *
     * 审核拒绝后：
     * 1. 当前申请变为 REJECTED
     * 2. 如果该物品已没有其他 PENDING 申请，则释放物品为 PUBLISHED
     */
    @Override
    public void review(ClaimReviewCommand command) {
        Long reviewerId = currentUserId();
        assertAdminOrStaff();

        LocalDateTime now = LocalDateTime.now();

        ClaimApplication application = claimApplicationMapper.selectById(command.getApplicationId());
        if (application == null || Boolean.TRUE.equals(application.getDeleted())) {
            throw new BusinessException("认领申请不存在");
        }

        if (application.getStatus() != ClaimStatus.PENDING) {
            throw new BusinessException("只有待审核申请才能审核");
        }

        LostItem item = lostItemMapper.selectById(application.getItemId());
        if (item == null || Boolean.TRUE.equals(item.getDeleted())) {
            throw new BusinessException("关联物品不存在");
        }

        if (item.getStatus() != LostItemStatus.CLAIMING) {
            throw new BusinessException("物品状态异常，不能审核该申请");
        }

        if (Boolean.TRUE.equals(command.getApproved())) {
            approveApplication(application, item, reviewerId, command.getReviewRemark(), now);
        } else {
            rejectApplication(application, item, reviewerId, command.getReviewRemark(), now);
        }
    }

    /**
     * 用户撤销自己的待审核申请。
     *
     * 规则：
     * 1. 只能撤销自己的申请
     * 2. 只有 PENDING 状态可撤销
     * 3. 如果撤销后该物品没有其他待审核申请，则释放物品重新进入 PUBLISHED
     */
    @Override
    public void cancel(Long applicationId) {
        Long currentUserId = currentUserId();
        LocalDateTime now = LocalDateTime.now();

        ClaimApplication application = claimApplicationMapper.selectById(applicationId);
        if (application == null || Boolean.TRUE.equals(application.getDeleted())) {
            throw new BusinessException("认领申请不存在");
        }

        if (!Objects.equals(application.getApplicantId(), currentUserId)) {
            throw new BusinessException("只能撤销自己的认领申请");
        }

        if (application.getStatus() != ClaimStatus.PENDING) {
            throw new BusinessException("当前申请状态不可撤销");
        }

        int updated = claimApplicationMapper.update(
                null,
                new LambdaUpdateWrapper<ClaimApplication>()
                        .eq(ClaimApplication::getId, applicationId)
                        .eq(ClaimApplication::getStatus, ClaimStatus.PENDING)
                        .set(ClaimApplication::getStatus, ClaimStatus.CANCELED)
                        .set(ClaimApplication::getUpdateTime, now)
        );

        if (updated != 1) {
            throw new BusinessException("申请状态已变化，请刷新后重试");
        }

        releaseItemIfNoPendingApplication(application.getItemId(), now);

        saveAuditLog(
                applicationId,
                currentUserId,
                ClaimAuditAction.CANCEL,
                ClaimStatus.PENDING,
                ClaimStatus.CANCELED,
                "用户主动撤销认领申请"
        );
    }

    private void approveApplication(
            ClaimApplication application,
            LostItem item,
            Long reviewerId,
            String remark,
            LocalDateTime now
    ) {
        int updatedApplication = claimApplicationMapper.update(
                null,
                new LambdaUpdateWrapper<ClaimApplication>()
                        .eq(ClaimApplication::getId, application.getId())
                        .eq(ClaimApplication::getStatus, ClaimStatus.PENDING)
                        .set(ClaimApplication::getStatus, ClaimStatus.APPROVED)
                        .set(ClaimApplication::getReviewerId, reviewerId)
                        .set(ClaimApplication::getReviewRemark, remark)
                        .set(ClaimApplication::getReviewTime, now)
                        .set(ClaimApplication::getUpdateTime, now)
        );

        if (updatedApplication != 1) {
            throw new BusinessException("申请状态已变化，审核失败");
        }

        /*
         * 并发控制点：
         * 物品审核通过只能发生一次。
         * 使用 CLAIMING + version 条件更新，防止两个管理员同时审核通过不同申请。
         */
        int updatedItem = lostItemMapper.update(
                null,
                new LambdaUpdateWrapper<LostItem>()
                        .eq(LostItem::getId, item.getId())
                        .eq(LostItem::getStatus, LostItemStatus.CLAIMING)
                        .eq(LostItem::getVersion, item.getVersion())
                        .set(LostItem::getStatus, LostItemStatus.CLAIMED)
                        .set(LostItem::getClaimApplicationId, application.getId())
                        .set(LostItem::getClaimUserId, application.getApplicantId())
                        .set(LostItem::getClaimTime, now)
                        .set(LostItem::getUpdateTime, now)
                        .setSql("version = version + 1")
        );

        if (updatedItem != 1) {
            throw new BusinessException("物品已被其他申请认领成功，请刷新后重试");
        }

        List<ClaimApplication> otherPendingApplications = claimApplicationMapper.selectList(
                new LambdaQueryWrapper<ClaimApplication>()
                        .eq(ClaimApplication::getItemId, item.getId())
                        .ne(ClaimApplication::getId, application.getId())
                        .eq(ClaimApplication::getStatus, ClaimStatus.PENDING)
        );

        if (!otherPendingApplications.isEmpty()) {
            claimApplicationMapper.update(
                    null,
                    new LambdaUpdateWrapper<ClaimApplication>()
                            .eq(ClaimApplication::getItemId, item.getId())
                            .ne(ClaimApplication::getId, application.getId())
                            .eq(ClaimApplication::getStatus, ClaimStatus.PENDING)
                            .set(ClaimApplication::getStatus, ClaimStatus.REJECTED)
                            .set(ClaimApplication::getReviewerId, reviewerId)
                            .set(ClaimApplication::getReviewRemark, "已有其他申请审核通过，系统自动拒绝")
                            .set(ClaimApplication::getReviewTime, now)
                            .set(ClaimApplication::getUpdateTime, now)
            );

            for (ClaimApplication other : otherPendingApplications) {
                saveAuditLog(
                        other.getId(),
                        reviewerId,
                        ClaimAuditAction.REJECT,
                        ClaimStatus.PENDING,
                        ClaimStatus.REJECTED,
                        "已有其他申请审核通过，系统自动拒绝"
                );
            }
        }

        saveAuditLog(
                application.getId(),
                reviewerId,
                ClaimAuditAction.APPROVE,
                ClaimStatus.PENDING,
                ClaimStatus.APPROVED,
                remark
        );
    }

    private void rejectApplication(
            ClaimApplication application,
            LostItem item,
            Long reviewerId,
            String remark,
            LocalDateTime now
    ) {
        int updatedApplication = claimApplicationMapper.update(
                null,
                new LambdaUpdateWrapper<ClaimApplication>()
                        .eq(ClaimApplication::getId, application.getId())
                        .eq(ClaimApplication::getStatus, ClaimStatus.PENDING)
                        .set(ClaimApplication::getStatus, ClaimStatus.REJECTED)
                        .set(ClaimApplication::getReviewerId, reviewerId)
                        .set(ClaimApplication::getReviewRemark, remark)
                        .set(ClaimApplication::getReviewTime, now)
                        .set(ClaimApplication::getUpdateTime, now)
        );

        if (updatedApplication != 1) {
            throw new BusinessException("申请状态已变化，审核失败");
        }

        releaseItemIfNoPendingApplication(item.getId(), now);

        saveAuditLog(
                application.getId(),
                reviewerId,
                ClaimAuditAction.REJECT,
                ClaimStatus.PENDING,
                ClaimStatus.REJECTED,
                remark
        );
    }

    private void releaseItemIfNoPendingApplication(Long itemId, LocalDateTime now) {
        Long pendingCount = claimApplicationMapper.selectCount(
                new LambdaQueryWrapper<ClaimApplication>()
                        .eq(ClaimApplication::getItemId, itemId)
                        .eq(ClaimApplication::getStatus, ClaimStatus.PENDING)
        );

        if (pendingCount > 0) {
            return;
        }

        LostItem latestItem = lostItemMapper.selectById(itemId);
        if (latestItem == null || latestItem.getStatus() != LostItemStatus.CLAIMING) {
            return;
        }

        lostItemMapper.update(
                null,
                new LambdaUpdateWrapper<LostItem>()
                        .eq(LostItem::getId, itemId)
                        .eq(LostItem::getStatus, LostItemStatus.CLAIMING)
                        .eq(LostItem::getVersion, latestItem.getVersion())
                        .set(LostItem::getStatus, LostItemStatus.PUBLISHED)
                        .set(LostItem::getUpdateTime, now)
                        .setSql("version = version + 1")
        );
    }

    private void saveAuditLog(
            Long applicationId,
            Long operatorId,
            ClaimAuditAction action,
            ClaimStatus beforeStatus,
            ClaimStatus afterStatus,
            String remark
    ) {
        ClaimAuditLog log = new ClaimAuditLog();
        log.setApplicationId(applicationId);
        log.setOperatorId(operatorId);
        log.setAction(action);
        log.setBeforeStatus(beforeStatus);
        log.setAfterStatus(afterStatus);
        log.setRemark(remark);
        log.setCreateTime(LocalDateTime.now());

        claimAuditLogMapper.insert(log);
    }

    private Long currentUserId() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        if (authentication == null || !(authentication.getPrincipal() instanceof LoginUser loginUser)) {
            throw new BusinessException("登录状态已失效");
        }
        return loginUser.getUserId();
    }

    private void assertAdminOrStaff() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        if (authentication == null || !(authentication.getPrincipal() instanceof LoginUser loginUser)) {
            throw new BusinessException("登录状态已失效");
        }

        if (!loginUser.hasAnyRole("ADMIN", "STAFF")) {
            throw new BusinessException("无审核权限，仅管理员或工作人员可操作");
        }
    }
}
```

---

## 2. PickupAppointmentServiceImpl（领取预约 + 时间冲突校验 + 交接闭环）

```java
package com.university.lostfound.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.university.lostfound.common.exception.BusinessException;
import com.university.lostfound.domain.dto.PickupAppointmentCreateCommand;
import com.university.lostfound.domain.dto.PickupAppointmentCompleteCommand;
import com.university.lostfound.domain.entity.ClaimApplication;
import com.university.lostfound.domain.entity.ClaimAuditLog;
import com.university.lostfound.domain.entity.LostItem;
import com.university.lostfound.domain.entity.PickupAppointment;
import com.university.lostfound.domain.enums.AppointmentStatus;
import com.university.lostfound.domain.enums.ClaimAuditAction;
import com.university.lostfound.domain.enums.ClaimStatus;
import com.university.lostfound.domain.enums.LostItemStatus;
import com.university.lostfound.domain.security.LoginUser;
import com.university.lostfound.mapper.ClaimApplicationMapper;
import com.university.lostfound.mapper.ClaimAuditLogMapper;
import com.university.lostfound.mapper.LostItemMapper;
import com.university.lostfound.mapper.PickupAppointmentMapper;
import com.university.lostfound.service.PickupAppointmentService;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.security.SecureRandom;
import java.time.Duration;
import java.time.LocalDateTime;
import java.util.Objects;

/**
 * 领取预约核心业务：
 * 1. 审核通过的认领申请才能预约领取
 * 2. 同一申请只能存在一个有效预约
 * 3. 同一地点、同一时间窗口限制预约容量
 * 4. 工作人员核销领取码后完成交接
 * 5. 交接完成后认领申请与物品进入终态
 */
@Service
@RequiredArgsConstructor
@Transactional
public class PickupAppointmentServiceImpl implements PickupAppointmentService {

    /**
     * 每个领取点同一时间段最大预约人数。
     * 实际项目中可放入系统配置表。
     */
    private static final int MAX_SLOT_CAPACITY = 4;

    /**
     * 每次领取预约固定占用 30 分钟。
     */
    private static final int SLOT_MINUTES = 30;

    private static final SecureRandom RANDOM = new SecureRandom();

    private final PickupAppointmentMapper pickupAppointmentMapper;
    private final ClaimApplicationMapper claimApplicationMapper;
    private final ClaimAuditLogMapper claimAuditLogMapper;
    private final LostItemMapper lostItemMapper;

    /**
     * 创建领取预约。
     *
     * 业务规则：
     * 1. 当前用户必须是认领申请人
     * 2. 申请必须已审核通过 APPROVED
     * 3. 物品必须处于 CLAIMED，表示已归属但未交接
     * 4. 同一申请不能重复预约
     * 5. 同一领取点同一时间窗口不能超过容量
     */
    @Override
    public Long create(PickupAppointmentCreateCommand command) {
        Long currentUserId = currentUserId();
        LocalDateTime now = LocalDateTime.now();

        ClaimApplication application = claimApplicationMapper.selectById(command.getApplicationId());
        if (application == null || Boolean.TRUE.equals(application.getDeleted())) {
            throw new BusinessException("认领申请不存在");
        }

        if (!Objects.equals(application.getApplicantId(), currentUserId)) {
            throw new BusinessException("只能为自己的认领申请预约领取");
        }

        if (application.getStatus() != ClaimStatus.APPROVED) {
            throw new BusinessException("只有审核通过的申请才能预约领取");
        }

        LostItem item = lostItemMapper.selectById(application.getItemId());
        if (item == null || Boolean.TRUE.equals(item.getDeleted())) {
            throw new BusinessException("关联物品不存在");
        }

        if (item.getStatus() != LostItemStatus.CLAIMED) {
            throw new BusinessException("物品当前状态不可预约领取");
        }

        if (!Objects.equals(item.getClaimApplicationId(), application.getId())) {
            throw new BusinessException("申请与物品认领关系不一致");
        }

        LocalDateTime startAt = command.getStartAt();
        LocalDateTime endAt = startAt.plusMinutes(SLOT_MINUTES);

        validateAppointmentTime(startAt, now);

        Long activeAppointmentCount = pickupAppointmentMapper.selectCount(
                new LambdaQueryWrapper<PickupAppointment>()
                        .eq(PickupAppointment::getApplicationId, application.getId())
                        .eq(PickupAppointment::getStatus, AppointmentStatus.RESERVED)
        );

        if (activeAppointmentCount > 0) {
            throw new BusinessException("当前申请已存在有效预约，请勿重复预约");
        }

        /*
         * 冲突校验：
         * 查询同一领取点与当前预约时间有交集的 RESERVED 记录。
         *
         * 时间重叠条件：
         * existing.startAt < newEndAt && existing.endAt > newStartAt
         *
         * last("FOR UPDATE") 的作用：
         * 在事务中锁住当前时间窗口内已有预约记录，降低并发超卖风险。
         * 数据库建议建立联合索引：
         * idx_appointment_place_time_status(place_id, start_at, end_at, status)
         */
        Long conflictCount = pickupAppointmentMapper.selectCount(
                new LambdaQueryWrapper<PickupAppointment>()
                        .eq(PickupAppointment::getPlaceId, command.getPlaceId())
                        .eq(PickupAppointment::getStatus, AppointmentStatus.RESERVED)
                        .lt(PickupAppointment::getStartAt, endAt)
                        .gt(PickupAppointment::getEndAt, startAt)
                        .last("FOR UPDATE")
        );

        if (conflictCount >= MAX_SLOT_CAPACITY) {
            throw new BusinessException("该时间段预约人数已满，请选择其他时间");
        }

        PickupAppointment appointment = new PickupAppointment();
        appointment.setApplicationId(application.getId());
        appointment.setItemId(item.getId());
        appointment.setApplicantId(currentUserId);
        appointment.setPlaceId(command.getPlaceId());
        appointment.setPlaceName(command.getPlaceName());
        appointment.setStartAt(startAt);
        appointment.setEndAt(endAt);
        appointment.setStatus(AppointmentStatus.RESERVED);
        appointment.setPickupCode(generatePickupCode());
        appointment.setCreateTime(now);
        appointment.setUpdateTime(now);
        appointment.setDeleted(false);

        pickupAppointmentMapper.insert(appointment);

        return appointment.getId();
    }

    /**
     * 取消领取预约。
     *
     * 业务规则：
     * 1. 申请人可以取消自己的预约
     * 2. 管理员或工作人员也可以取消
     * 3. 已完成的预约不能取消
     * 4. 预约开始前 30 分钟内不允许用户主动取消，防止资源浪费
     */
    @Override
    public void cancel(Long appointmentId) {
        Long currentUserId = currentUserId();
        LocalDateTime now = LocalDateTime.now();

        PickupAppointment appointment = pickupAppointmentMapper.selectById(appointmentId);
        if (appointment == null || Boolean.TRUE.equals(appointment.getDeleted())) {
            throw new BusinessException("预约记录不存在");
        }

        if (appointment.getStatus() != AppointmentStatus.RESERVED) {
            throw new BusinessException("当前预约状态不可取消");
        }

        boolean operatorIsOwner = Objects.equals(appointment.getApplicantId(), currentUserId);
        boolean operatorIsStaff = hasAnyRole("ADMIN", "STAFF");

        if (!operatorIsOwner && !operatorIsStaff) {
            throw new BusinessException("无权限取消该预约");
        }

        if (operatorIsOwner && !operatorIsStaff) {
            long minutesToStart = Duration.between(now, appointment.getStartAt()).toMinutes();
            if (minutesToStart < 30) {
                throw new BusinessException("距离预约开始不足30分钟，不能自行取消，请联系工作人员");
            }
        }

        int updated = pickupAppointmentMapper.update(
                null,
                new LambdaUpdateWrapper<PickupAppointment>()
                        .eq(PickupAppointment::getId, appointmentId)
                        .eq(PickupAppointment::getStatus, AppointmentStatus.RESERVED)
                        .set(PickupAppointment::getStatus, AppointmentStatus.CANCELED)
                        .set(PickupAppointment::getCancelUserId, currentUserId)
                        .set(PickupAppointment::getCancelTime, now)
                        .set(PickupAppointment::getUpdateTime, now)
        );

        if (updated != 1) {
            throw new BusinessException("预约状态已变化，请刷新后重试");
        }
    }

    /**
     * 工作人员核销领取。
     *
     * 业务规则：
     * 1. 只有 ADMIN / STAFF 能核销
     * 2. 预约必须是 RESERVED
     * 3. 核销码必须正确
     * 4. 只能在预约开始前后 30 分钟窗口内核销
     * 5. 核销后：
     *    - 预约变为 COMPLETED
     *    - 认领申请 APPROVED -> PICKED_UP
     *    - 物品 CLAIMED -> ARCHIVED
     */
    @Override
    public void complete(PickupAppointmentCompleteCommand command) {
        Long operatorId = currentUserId();
        assertAdminOrStaff();

        LocalDateTime now = LocalDateTime.now();

        PickupAppointment appointment = pickupAppointmentMapper.selectById(command.getAppointmentId());
        if (appointment == null || Boolean.TRUE.equals(appointment.getDeleted())) {
            throw new BusinessException("预约记录不存在");
        }

        if (appointment.getStatus() != AppointmentStatus.RESERVED) {
            throw new BusinessException("只有待领取预约才能核销");
        }

        if (!Objects.equals(appointment.getPickupCode(), command.getPickupCode())) {
            throw new BusinessException("领取码错误，核销失败");
        }

        LocalDateTime earliest = appointment.getStartAt().minusMinutes(30);
        LocalDateTime latest = appointment.getEndAt().plusMinutes(30);
        if (now.isBefore(earliest) || now.isAfter(latest)) {
            throw new BusinessException("当前不在允许核销时间范围内");
        }

        ClaimApplication application = claimApplicationMapper.selectById(appointment.getApplicationId());
        if (application == null || Boolean.TRUE.equals(application.getDeleted())) {
            throw new BusinessException("认领申请不存在");
        }

        if (application.getStatus() != ClaimStatus.APPROVED) {
            throw new BusinessException("认领申请状态异常，不能完成领取");
        }

        LostItem item = lostItemMapper.selectById(appointment.getItemId());
        if (item == null || Boolean.TRUE.equals(item.getDeleted())) {
            throw new BusinessException("物品不存在");
        }

        if (item.getStatus() != LostItemStatus.CLAIMED) {
            throw new BusinessException("物品状态异常，不能完成领取");
        }

        if (!Objects.equals(item.getClaimApplicationId(), application.getId())) {
            throw new BusinessException("物品与认领申请关系不一致，禁止核销");
        }

        int updatedAppointment = pickupAppointmentMapper.update(
                null,
                new LambdaUpdateWrapper<PickupAppointment>()
                        .eq(PickupAppointment::getId, appointment.getId())
                        .eq(PickupAppointment::getStatus, AppointmentStatus.RESERVED)
                        .set(PickupAppointment::getStatus, AppointmentStatus.COMPLETED)
                        .set(PickupAppointment::getCompleteUserId, operatorId)
                        .set(PickupAppointment::getCompleteTime, now)
                        .set(PickupAppointment::getUpdateTime, now)
        );

        if (updatedAppointment != 1) {
            throw new BusinessException("预约状态已变化，请刷新后重试");
        }

        int updatedApplication = claimApplicationMapper.update(
                null,
                new LambdaUpdateWrapper<ClaimApplication>()
                        .eq(ClaimApplication::getId, application.getId())
                        .eq(ClaimApplication::getStatus, ClaimStatus.APPROVED)
                        .set(ClaimApplication::getStatus, ClaimStatus.PICKED_UP)
                        .set(ClaimApplication::getPickupTime, now)
                        .set(ClaimApplication::getUpdateTime, now)
        );

        if (updatedApplication != 1) {
            throw new BusinessException("认领申请状态已变化，核销失败");
        }

        /*
         * 最终交接并发控制：
         * 使用 CLAIMED + version 条件更新，防止重复核销导致物品重复归档。
         */
        int updatedItem = lostItemMapper.update(
                null,
                new LambdaUpdateWrapper<LostItem>()
                        .eq(LostItem::getId, item.getId())
                        .eq(LostItem::getStatus, LostItemStatus.CLAIMED)
                        .eq(LostItem::getVersion, item.getVersion())
                        .set(LostItem::getStatus, LostItemStatus.ARCHIVED)
                        .set(LostItem::getArchiveTime, now)
                        .set(LostItem::getUpdateTime, now)
                        .setSql("version = version + 1")
        );

        if (updatedItem != 1) {
            throw new BusinessException("物品状态已变化，核销失败");
        }

        saveAuditLog(
                application.getId(),
                operatorId,
                ClaimAuditAction.PICKUP,
                ClaimStatus.APPROVED,
                ClaimStatus.PICKED_UP,
                "工作人员核销领取，物品完成交接归档"
        );
    }

    private void validateAppointmentTime(LocalDateTime startAt, LocalDateTime now) {
        if (startAt == null) {
            throw new BusinessException("预约开始时间不能为空");
        }

        if (startAt.isBefore(now.plusHours(1))) {
            throw new BusinessException("预约时间至少需要提前1小时");
        }

        if (startAt.isAfter(now.plusDays(7))) {
            throw new BusinessException("仅支持预约未来7天内的领取时间");
        }

        if (startAt.getMinute() != 0 && startAt.getMinute() != 30) {
            throw new BusinessException("预约时间必须是整点或半点");
        }

        int hour = startAt.getHour();
        if (hour < 8 || hour >= 18) {
            throw new BusinessException("领取时间仅支持 08:00 - 18:00");
        }
    }

    private String generatePickupCode() {
        int code = RANDOM.nextInt(900000) + 100000;
        return String.valueOf(code);
    }

    private void saveAuditLog(
            Long applicationId,
            Long operatorId,
            ClaimAuditAction action,
            ClaimStatus beforeStatus,
            ClaimStatus afterStatus,
            String remark
    ) {
        ClaimAuditLog log = new ClaimAuditLog();
        log.setApplicationId(applicationId);
        log.setOperatorId(operatorId);
        log.setAction(action);
        log.setBeforeStatus(beforeStatus);
        log.setAfterStatus(afterStatus);
        log.setRemark(remark);
        log.setCreateTime(LocalDateTime.now());

        claimAuditLogMapper.insert(log);
    }

    private Long currentUserId() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        if (authentication == null || !(authentication.getPrincipal() instanceof LoginUser loginUser)) {
            throw new BusinessException("登录状态已失效");
        }
        return loginUser.getUserId();
    }

    private boolean hasAnyRole(String... roles) {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        if (authentication == null || !(authentication.getPrincipal() instanceof LoginUser loginUser)) {
            return false;
        }
        return loginUser.hasAnyRole(roles);
    }

    private void assertAdminOrStaff() {
        if (!hasAnyRole("ADMIN", "STAFF")) {
            throw new BusinessException("无核销权限，仅管理员或工作人员可操作");
        }
    }
}
```
