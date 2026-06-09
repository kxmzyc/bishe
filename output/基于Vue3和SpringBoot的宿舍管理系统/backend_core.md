## 1. 宿舍床位分配 / 调宿审核核心 Service

```java
package com.example.dorm.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.example.dorm.dto.AllocateStudentDTO;
import com.example.dorm.dto.ApproveChangeApplyDTO;
import com.example.dorm.dto.SubmitChangeApplyDTO;
import com.example.dorm.entity.Bed;
import com.example.dorm.entity.DormAllocation;
import com.example.dorm.entity.DormChangeApply;
import com.example.dorm.entity.DormRoom;
import com.example.dorm.entity.Student;
import com.example.dorm.mapper.BedMapper;
import com.example.dorm.mapper.DormAllocationMapper;
import com.example.dorm.mapper.DormChangeApplyMapper;
import com.example.dorm.mapper.DormRoomMapper;
import com.example.dorm.mapper.StudentMapper;
import com.example.dorm.service.DormAllocationService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import java.time.LocalDateTime;
import java.util.Objects;

/**
 * 宿舍床位分配与调宿审核核心业务
 *
 * 关键业务复杂点：
 * 1. 床位库存扣减：通过条件 UPDATE 实现并发安全抢占床位
 * 2. 学生入住状态校验：一个学生同一时间只能存在一条有效住宿记录
 * 3. 调宿审核流：提交申请 -> 管理员审核 -> 释放原床位 -> 占用新床位
 * 4. 状态机控制：避免重复审核、重复入住、重复退宿
 */
@Service
@RequiredArgsConstructor
@Transactional(rollbackFor = Exception.class)
public class DormAllocationServiceImpl implements DormAllocationService {

    private final StudentMapper studentMapper;
    private final DormRoomMapper dormRoomMapper;
    private final BedMapper bedMapper;
    private final DormAllocationMapper dormAllocationMapper;
    private final DormChangeApplyMapper dormChangeApplyMapper;

    private static final String STUDENT_STATUS_NORMAL = "NORMAL";

    private static final String BED_STATUS_FREE = "FREE";
    private static final String BED_STATUS_OCCUPIED = "OCCUPIED";
    private static final String BED_STATUS_LOCKED = "LOCKED";

    private static final String ALLOCATION_STATUS_ACTIVE = "ACTIVE";
    private static final String ALLOCATION_STATUS_CHECKED_OUT = "CHECKED_OUT";

    private static final String APPLY_STATUS_PENDING = "PENDING";
    private static final String APPLY_STATUS_APPROVED = "APPROVED";
    private static final String APPLY_STATUS_REJECTED = "REJECTED";
    private static final String APPLY_STATUS_CANCELED = "CANCELED";

    /**
     * 新生入住分配床位
     *
     * 并发控制说明：
     * 1. 不直接 select 后 update，否则高并发下可能出现两个学生占用同一床位
     * 2. 使用 UPDATE bed SET status = OCCUPIED WHERE id = ? AND status = FREE
     * 3. affectedRows == 1 才代表抢占床位成功
     */
    @Override
    public Long allocateStudent(AllocateStudentDTO dto, Long operatorId) {
        Student student = studentMapper.selectById(dto.getStudentId());
        if (student == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "学生不存在");
        }
        if (!STUDENT_STATUS_NORMAL.equals(student.getStatus())) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "学生状态异常，不能分配宿舍");
        }

        Bed bed = bedMapper.selectById(dto.getBedId());
        if (bed == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "床位不存在");
        }

        DormRoom room = dormRoomMapper.selectById(bed.getRoomId());
        if (room == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "床位所属宿舍不存在");
        }

        if (!Objects.equals(room.getGenderLimit(), student.getGender())) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "宿舍性别限制与学生性别不匹配");
        }

        assertStudentHasNoActiveAllocation(dto.getStudentId());

        // 并发安全扣减床位库存：只有 FREE 状态才能改为 OCCUPIED
        int updated = bedMapper.update(null, new LambdaUpdateWrapper<Bed>()
                .eq(Bed::getId, dto.getBedId())
                .eq(Bed::getStatus, BED_STATUS_FREE)
                .set(Bed::getStatus, BED_STATUS_OCCUPIED)
                .set(Bed::getStudentId, dto.getStudentId())
                .set(Bed::getUpdateTime, LocalDateTime.now()));

        if (updated != 1) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "床位已被占用，请重新选择");
        }

        DormAllocation allocation = new DormAllocation();
        allocation.setStudentId(dto.getStudentId());
        allocation.setRoomId(bed.getRoomId());
        allocation.setBedId(dto.getBedId());
        allocation.setStatus(ALLOCATION_STATUS_ACTIVE);
        allocation.setCheckInTime(LocalDateTime.now());
        allocation.setRemark(dto.getRemark());
        allocation.setCreateBy(operatorId);
        allocation.setCreateTime(LocalDateTime.now());
        allocation.setUpdateTime(LocalDateTime.now());

        dormAllocationMapper.insert(allocation);

        // 更新宿舍已住人数，同样使用条件更新，避免超员
        int roomUpdated = dormRoomMapper.update(null, new LambdaUpdateWrapper<DormRoom>()
                .eq(DormRoom::getId, bed.getRoomId())
                .lt(DormRoom::getCurrentCount, room.getCapacity())
                .setSql("current_count = current_count + 1")
                .set(DormRoom::getUpdateTime, LocalDateTime.now()));

        if (roomUpdated != 1) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "宿舍人数已满，分配失败");
        }

        return allocation.getId();
    }

    /**
     * 学生提交调宿申请
     *
     * 规则：
     * 1. 学生必须已有有效住宿记录
     * 2. 同一学生不能存在未处理调宿申请
     * 3. 目标床位必须空闲
     * 4. 目标宿舍性别限制必须匹配
     */
    @Override
    public Long submitChangeApply(SubmitChangeApplyDTO dto) {
        Student student = studentMapper.selectById(dto.getStudentId());
        if (student == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "学生不存在");
        }

        DormAllocation currentAllocation = getActiveAllocation(dto.getStudentId());
        if (currentAllocation == null) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "当前学生未入住，不能申请调宿");
        }

        if (Objects.equals(currentAllocation.getBedId(), dto.getTargetBedId())) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "目标床位不能与当前床位相同");
        }

        Long pendingCount = dormChangeApplyMapper.selectCount(new LambdaQueryWrapper<DormChangeApply>()
                .eq(DormChangeApply::getStudentId, dto.getStudentId())
                .eq(DormChangeApply::getStatus, APPLY_STATUS_PENDING));

        if (pendingCount > 0) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "存在待审核调宿申请，请勿重复提交");
        }

        Bed targetBed = bedMapper.selectById(dto.getTargetBedId());
        if (targetBed == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "目标床位不存在");
        }
        if (!BED_STATUS_FREE.equals(targetBed.getStatus())) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "目标床位已被占用");
        }

        DormRoom targetRoom = dormRoomMapper.selectById(targetBed.getRoomId());
        if (targetRoom == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "目标宿舍不存在");
        }
        if (!Objects.equals(targetRoom.getGenderLimit(), student.getGender())) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "目标宿舍性别限制与学生性别不匹配");
        }

        DormChangeApply apply = new DormChangeApply();
        apply.setStudentId(dto.getStudentId());
        apply.setOldRoomId(currentAllocation.getRoomId());
        apply.setOldBedId(currentAllocation.getBedId());
        apply.setTargetRoomId(targetRoom.getId());
        apply.setTargetBedId(targetBed.getId());
        apply.setReason(dto.getReason());
        apply.setStatus(APPLY_STATUS_PENDING);
        apply.setCreateTime(LocalDateTime.now());
        apply.setUpdateTime(LocalDateTime.now());

        dormChangeApplyMapper.insert(apply);
        return apply.getId();
    }

    /**
     * 审核调宿申请
     *
     * 审核通过时的核心步骤：
     * 1. 将申请状态从 PENDING 改为 APPROVED，防止重复审核
     * 2. 抢占目标床位：FREE -> OCCUPIED
     * 3. 释放原床位：OCCUPIED -> FREE
     * 4. 原住宿记录退宿
     * 5. 新增有效住宿记录
     * 6. 更新两个宿舍的人数
     *
     * 任意一步失败都会触发事务回滚。
     */
    @Override
    public void approveChangeApply(ApproveChangeApplyDTO dto, Long auditorId) {
        DormChangeApply apply = dormChangeApplyMapper.selectById(dto.getApplyId());
        if (apply == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "调宿申请不存在");
        }
        if (!APPLY_STATUS_PENDING.equals(apply.getStatus())) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "调宿申请已处理，不能重复审核");
        }

        if (!dto.getApproved()) {
            rejectChangeApply(apply, dto.getAuditRemark(), auditorId);
            return;
        }

        DormAllocation currentAllocation = getActiveAllocation(apply.getStudentId());
        if (currentAllocation == null) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "学生当前无有效住宿记录，不能调宿");
        }
        if (!Objects.equals(currentAllocation.getBedId(), apply.getOldBedId())) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "学生当前床位已变化，请重新提交调宿申请");
        }

        // 第一步：申请状态机流转，PENDING -> APPROVED
        int applyUpdated = dormChangeApplyMapper.update(null, new LambdaUpdateWrapper<DormChangeApply>()
                .eq(DormChangeApply::getId, apply.getId())
                .eq(DormChangeApply::getStatus, APPLY_STATUS_PENDING)
                .set(DormChangeApply::getStatus, APPLY_STATUS_APPROVED)
                .set(DormChangeApply::getAuditRemark, dto.getAuditRemark())
                .set(DormChangeApply::getAuditBy, auditorId)
                .set(DormChangeApply::getAuditTime, LocalDateTime.now())
                .set(DormChangeApply::getUpdateTime, LocalDateTime.now()));

        if (applyUpdated != 1) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "调宿申请状态已变化，请刷新后重试");
        }

        // 第二步：抢占目标床位，避免审核期间被其他流程占用
        int targetBedUpdated = bedMapper.update(null, new LambdaUpdateWrapper<Bed>()
                .eq(Bed::getId, apply.getTargetBedId())
                .eq(Bed::getStatus, BED_STATUS_FREE)
                .set(Bed::getStatus, BED_STATUS_OCCUPIED)
                .set(Bed::getStudentId, apply.getStudentId())
                .set(Bed::getUpdateTime, LocalDateTime.now()));

        if (targetBedUpdated != 1) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "目标床位已被占用，调宿失败");
        }

        // 第三步：原床位释放
        int oldBedUpdated = bedMapper.update(null, new LambdaUpdateWrapper<Bed>()
                .eq(Bed::getId, apply.getOldBedId())
                .eq(Bed::getStudentId, apply.getStudentId())
                .eq(Bed::getStatus, BED_STATUS_OCCUPIED)
                .set(Bed::getStatus, BED_STATUS_FREE)
                .set(Bed::getStudentId, null)
                .set(Bed::getUpdateTime, LocalDateTime.now()));

        if (oldBedUpdated != 1) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "原床位状态异常，调宿失败");
        }

        // 第四步：原住宿记录退宿
        int allocationUpdated = dormAllocationMapper.update(null, new LambdaUpdateWrapper<DormAllocation>()
                .eq(DormAllocation::getId, currentAllocation.getId())
                .eq(DormAllocation::getStatus, ALLOCATION_STATUS_ACTIVE)
                .set(DormAllocation::getStatus, ALLOCATION_STATUS_CHECKED_OUT)
                .set(DormAllocation::getCheckOutTime, LocalDateTime.now())
                .set(DormAllocation::getUpdateTime, LocalDateTime.now()));

        if (allocationUpdated != 1) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "住宿记录状态异常，调宿失败");
        }

        // 第五步：新增目标床位住宿记录
        DormAllocation newAllocation = new DormAllocation();
        newAllocation.setStudentId(apply.getStudentId());
        newAllocation.setRoomId(apply.getTargetRoomId());
        newAllocation.setBedId(apply.getTargetBedId());
        newAllocation.setStatus(ALLOCATION_STATUS_ACTIVE);
        newAllocation.setCheckInTime(LocalDateTime.now());
        newAllocation.setRemark("调宿申请通过，申请ID：" + apply.getId());
        newAllocation.setCreateBy(auditorId);
        newAllocation.setCreateTime(LocalDateTime.now());
        newAllocation.setUpdateTime(LocalDateTime.now());

        dormAllocationMapper.insert(newAllocation);

        // 第六步：维护宿舍人数
        updateRoomCountAfterChange(apply.getOldRoomId(), apply.getTargetRoomId());
    }

    /**
     * 学生退宿
     *
     * 规则：
     * 1. 只能对 ACTIVE 住宿记录退宿
     * 2. 床位必须属于该学生
     * 3. 退宿后释放床位并减少宿舍已住人数
     */
    @Override
    public void checkoutStudent(Long studentId, Long operatorId, String remark) {
        DormAllocation allocation = getActiveAllocation(studentId);
        if (allocation == null) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "学生当前无有效住宿记录");
        }

        int allocationUpdated = dormAllocationMapper.update(null, new LambdaUpdateWrapper<DormAllocation>()
                .eq(DormAllocation::getId, allocation.getId())
                .eq(DormAllocation::getStatus, ALLOCATION_STATUS_ACTIVE)
                .set(DormAllocation::getStatus, ALLOCATION_STATUS_CHECKED_OUT)
                .set(DormAllocation::getCheckOutTime, LocalDateTime.now())
                .set(DormAllocation::getUpdateBy, operatorId)
                .set(DormAllocation::getRemark, remark)
                .set(DormAllocation::getUpdateTime, LocalDateTime.now()));

        if (allocationUpdated != 1) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "住宿记录状态已变化，请刷新后重试");
        }

        int bedUpdated = bedMapper.update(null, new LambdaUpdateWrapper<Bed>()
                .eq(Bed::getId, allocation.getBedId())
                .eq(Bed::getStudentId, studentId)
                .eq(Bed::getStatus, BED_STATUS_OCCUPIED)
                .set(Bed::getStatus, BED_STATUS_FREE)
                .set(Bed::getStudentId, null)
                .set(Bed::getUpdateTime, LocalDateTime.now()));

        if (bedUpdated != 1) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "床位状态异常，退宿失败");
        }

        int roomUpdated = dormRoomMapper.update(null, new LambdaUpdateWrapper<DormRoom>()
                .eq(DormRoom::getId, allocation.getRoomId())
                .gt(DormRoom::getCurrentCount, 0)
                .setSql("current_count = current_count - 1")
                .set(DormRoom::getUpdateTime, LocalDateTime.now()));

        if (roomUpdated != 1) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "宿舍人数异常，退宿失败");
        }

        // 退宿后取消该学生未审核调宿申请，避免脏流程继续审核
        dormChangeApplyMapper.update(null, new LambdaUpdateWrapper<DormChangeApply>()
                .eq(DormChangeApply::getStudentId, studentId)
                .eq(DormChangeApply::getStatus, APPLY_STATUS_PENDING)
                .set(DormChangeApply::getStatus, APPLY_STATUS_CANCELED)
                .set(DormChangeApply::getAuditRemark, "学生已退宿，系统自动取消调宿申请")
                .set(DormChangeApply::getAuditBy, operatorId)
                .set(DormChangeApply::getAuditTime, LocalDateTime.now())
                .set(DormChangeApply::getUpdateTime, LocalDateTime.now()));
    }

    private void rejectChangeApply(DormChangeApply apply, String auditRemark, Long auditorId) {
        int updated = dormChangeApplyMapper.update(null, new LambdaUpdateWrapper<DormChangeApply>()
                .eq(DormChangeApply::getId, apply.getId())
                .eq(DormChangeApply::getStatus, APPLY_STATUS_PENDING)
                .set(DormChangeApply::getStatus, APPLY_STATUS_REJECTED)
                .set(DormChangeApply::getAuditRemark, auditRemark)
                .set(DormChangeApply::getAuditBy, auditorId)
                .set(DormChangeApply::getAuditTime, LocalDateTime.now())
                .set(DormChangeApply::getUpdateTime, LocalDateTime.now()));

        if (updated != 1) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "调宿申请状态已变化，请刷新后重试");
        }
    }

    private DormAllocation getActiveAllocation(Long studentId) {
        return dormAllocationMapper.selectOne(new LambdaQueryWrapper<DormAllocation>()
                .eq(DormAllocation::getStudentId, studentId)
                .eq(DormAllocation::getStatus, ALLOCATION_STATUS_ACTIVE)
                .last("LIMIT 1"));
    }

    private void assertStudentHasNoActiveAllocation(Long studentId) {
        Long count = dormAllocationMapper.selectCount(new LambdaQueryWrapper<DormAllocation>()
                .eq(DormAllocation::getStudentId, studentId)
                .eq(DormAllocation::getStatus, ALLOCATION_STATUS_ACTIVE));

        if (count > 0) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "学生已存在有效住宿记录，不能重复分配");
        }
    }

    private void updateRoomCountAfterChange(Long oldRoomId, Long targetRoomId) {
        int oldRoomUpdated = dormRoomMapper.update(null, new LambdaUpdateWrapper<DormRoom>()
                .eq(DormRoom::getId, oldRoomId)
                .gt(DormRoom::getCurrentCount, 0)
                .setSql("current_count = current_count - 1")
                .set(DormRoom::getUpdateTime, LocalDateTime.now()));

        if (oldRoomUpdated != 1) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "原宿舍人数异常，调宿失败");
        }

        DormRoom targetRoom = dormRoomMapper.selectById(targetRoomId);
        if (targetRoom == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "目标宿舍不存在");
        }

        int targetRoomUpdated = dormRoomMapper.update(null, new LambdaUpdateWrapper<DormRoom>()
                .eq(DormRoom::getId, targetRoomId)
                .lt(DormRoom::getCurrentCount, targetRoom.getCapacity())
                .setSql("current_count = current_count + 1")
                .set(DormRoom::getUpdateTime, LocalDateTime.now()));

        if (targetRoomUpdated != 1) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "目标宿舍人数已满，调宿失败");
        }
    }
}
```

---

## 2. 宿舍报修工单 / 预约冲突 / 状态机核心 Service

```java
package com.example.dorm.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.example.dorm.dto.AcceptRepairOrderDTO;
import com.example.dorm.dto.CancelRepairOrderDTO;
import com.example.dorm.dto.ConfirmRepairOrderDTO;
import com.example.dorm.dto.CreateRepairOrderDTO;
import com.example.dorm.dto.FinishRepairOrderDTO;
import com.example.dorm.entity.DormAllocation;
import com.example.dorm.entity.RepairOrder;
import com.example.dorm.entity.RepairWorker;
import com.example.dorm.entity.Student;
import com.example.dorm.mapper.DormAllocationMapper;
import com.example.dorm.mapper.RepairOrderMapper;
import com.example.dorm.mapper.RepairWorkerMapper;
import com.example.dorm.mapper.StudentMapper;
import com.example.dorm.service.RepairOrderService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Objects;

/**
 * 宿舍报修工单核心业务
 *
 * 关键业务复杂点：
 * 1. 预约冲突校验：同一宿舍、同一时间段不能存在多个活跃维修预约
 * 2. 工单状态机：SUBMITTED -> ACCEPTED -> PROCESSING -> FINISHED -> CONFIRMED
 * 3. 权限边界：学生只能操作自己的工单，维修工只能操作分配给自己的工单
 * 4. 并发控制：接单、开工、完工、确认均使用 status 条件更新，防止重复操作
 */
@Service
@RequiredArgsConstructor
@Transactional(rollbackFor = Exception.class)
public class RepairOrderServiceImpl implements RepairOrderService {

    private final StudentMapper studentMapper;
    private final DormAllocationMapper dormAllocationMapper;
    private final RepairOrderMapper repairOrderMapper;
    private final RepairWorkerMapper repairWorkerMapper;

    private static final String ALLOCATION_STATUS_ACTIVE = "ACTIVE";

    private static final String WORKER_STATUS_ENABLED = "ENABLED";

    private static final String ORDER_STATUS_SUBMITTED = "SUBMITTED";
    private static final String ORDER_STATUS_ACCEPTED = "ACCEPTED";
    private static final String ORDER_STATUS_PROCESSING = "PROCESSING";
    private static final String ORDER_STATUS_FINISHED = "FINISHED";
    private static final String ORDER_STATUS_CONFIRMED = "CONFIRMED";
    private static final String ORDER_STATUS_CANCELED = "CANCELED";

    private static final List<String> ACTIVE_STATUSES = List.of(
            ORDER_STATUS_SUBMITTED,
            ORDER_STATUS_ACCEPTED,
            ORDER_STATUS_PROCESSING
    );

    /**
     * 学生创建报修工单
     *
     * 规则：
     * 1. 学生必须处于有效入住状态
     * 2. 预约开始时间必须早于结束时间，且不能预约过去时间
     * 3. 同一宿舍在预约时间段内不能存在未完成维修工单
     */
    @Override
    public Long createOrder(CreateRepairOrderDTO dto) {
        Student student = studentMapper.selectById(dto.getStudentId());
        if (student == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "学生不存在");
        }

        DormAllocation allocation = dormAllocationMapper.selectOne(new LambdaQueryWrapper<DormAllocation>()
                .eq(DormAllocation::getStudentId, dto.getStudentId())
                .eq(DormAllocation::getStatus, ALLOCATION_STATUS_ACTIVE)
                .last("LIMIT 1"));

        if (allocation == null) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "学生未入住，不能提交报修");
        }

        validateAppointmentTime(dto.getAppointmentStartTime(), dto.getAppointmentEndTime());
        assertNoAppointmentConflict(
                allocation.getRoomId(),
                dto.getAppointmentStartTime(),
                dto.getAppointmentEndTime(),
                null
        );

        RepairOrder order = new RepairOrder();
        order.setStudentId(dto.getStudentId());
        order.setRoomId(allocation.getRoomId());
        order.setBedId(allocation.getBedId());
        order.setRepairType(dto.getRepairType());
        order.setTitle(dto.getTitle());
        order.setDescription(dto.getDescription());
        order.setAppointmentStartTime(dto.getAppointmentStartTime());
        order.setAppointmentEndTime(dto.getAppointmentEndTime());
        order.setStatus(ORDER_STATUS_SUBMITTED);
        order.setCreateTime(LocalDateTime.now());
        order.setUpdateTime(LocalDateTime.now());

        repairOrderMapper.insert(order);
        return order.getId();
    }

    /**
     * 维修工接单
     *
     * 并发控制：
     * 1. 多个维修工可能同时抢同一个工单
     * 2. 使用 WHERE id = ? AND status = SUBMITTED AND worker_id IS NULL
     * 3. affectedRows == 1 才代表接单成功
     */
    @Override
    public void acceptOrder(AcceptRepairOrderDTO dto) {
        RepairWorker worker = repairWorkerMapper.selectById(dto.getWorkerId());
        if (worker == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "维修工不存在");
        }
        if (!WORKER_STATUS_ENABLED.equals(worker.getStatus())) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "维修工账号已禁用，不能接单");
        }

        RepairOrder order = repairOrderMapper.selectById(dto.getOrderId());
        if (order == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "报修工单不存在");
        }

        if (!ORDER_STATUS_SUBMITTED.equals(order.getStatus())) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "当前工单状态不能接单");
        }

        // 接单前再次校验维修工在该时间段是否已有其他任务
        assertWorkerNoTimeConflict(
                dto.getWorkerId(),
                order.getAppointmentStartTime(),
                order.getAppointmentEndTime(),
                order.getId()
        );

        int updated = repairOrderMapper.update(null, new LambdaUpdateWrapper<RepairOrder>()
                .eq(RepairOrder::getId, dto.getOrderId())
                .eq(RepairOrder::getStatus, ORDER_STATUS_SUBMITTED)
                .isNull(RepairOrder::getWorkerId)
                .set(RepairOrder::getWorkerId, dto.getWorkerId())
                .set(RepairOrder::getStatus, ORDER_STATUS_ACCEPTED)
                .set(RepairOrder::getAcceptTime, LocalDateTime.now())
                .set(RepairOrder::getUpdateTime, LocalDateTime.now()));

        if (updated != 1) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "工单已被其他维修工接单");
        }
    }

    /**
     * 维修工开始维修
     *
     * 权限边界：
     * 只有接单的维修工本人才能将工单从 ACCEPTED 推进到 PROCESSING。
     */
    @Override
    public void startRepair(Long orderId, Long workerId) {
        RepairOrder order = getOrderOrThrow(orderId);
        assertWorkerOwnsOrder(order, workerId);

        int updated = repairOrderMapper.update(null, new LambdaUpdateWrapper<RepairOrder>()
                .eq(RepairOrder::getId, orderId)
                .eq(RepairOrder::getWorkerId, workerId)
                .eq(RepairOrder::getStatus, ORDER_STATUS_ACCEPTED)
                .set(RepairOrder::getStatus, ORDER_STATUS_PROCESSING)
                .set(RepairOrder::getStartRepairTime, LocalDateTime.now())
                .set(RepairOrder::getUpdateTime, LocalDateTime.now()));

        if (updated != 1) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "工单状态已变化，不能开始维修");
        }
    }

    /**
     * 维修工完成维修
     *
     * 规则：
     * 1. 只有 PROCESSING 状态才能完工
     * 2. 必须填写维修结果，便于学生确认和管理员追溯
     */
    @Override
    public void finishRepair(FinishRepairOrderDTO dto) {
        if (dto.getFinishRemark() == null || dto.getFinishRemark().isBlank()) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "维修结果不能为空");
        }

        RepairOrder order = getOrderOrThrow(dto.getOrderId());
        assertWorkerOwnsOrder(order, dto.getWorkerId());

        int updated = repairOrderMapper.update(null, new LambdaUpdateWrapper<RepairOrder>()
                .eq(RepairOrder::getId, dto.getOrderId())
                .eq(RepairOrder::getWorkerId, dto.getWorkerId())
                .eq(RepairOrder::getStatus, ORDER_STATUS_PROCESSING)
                .set(RepairOrder::getStatus, ORDER_STATUS_FINISHED)
                .set(RepairOrder::getFinishTime, LocalDateTime.now())
                .set(RepairOrder::getFinishRemark, dto.getFinishRemark())
                .set(RepairOrder::getMaterialCost, dto.getMaterialCost())
                .set(RepairOrder::getUpdateTime, LocalDateTime.now()));

        if (updated != 1) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "工单状态已变化，不能完工");
        }
    }

    /**
     * 学生确认维修完成并评分
     *
     * 权限边界：
     * 只有报修学生本人可以确认。
     *
     * 评分规则：
     * 1. 分数范围 1 ~ 5
     * 2. 只有 FINISHED 状态才能确认
     */
    @Override
    public void confirmOrder(ConfirmRepairOrderDTO dto) {
        RepairOrder order = getOrderOrThrow(dto.getOrderId());

        if (!Objects.equals(order.getStudentId(), dto.getStudentId())) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "只能确认自己的报修工单");
        }

        if (dto.getScore() == null || dto.getScore() < 1 || dto.getScore() > 5) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "维修评分必须在 1 到 5 分之间");
        }

        int updated = repairOrderMapper.update(null, new LambdaUpdateWrapper<RepairOrder>()
                .eq(RepairOrder::getId, dto.getOrderId())
                .eq(RepairOrder::getStudentId, dto.getStudentId())
                .eq(RepairOrder::getStatus, ORDER_STATUS_FINISHED)
                .set(RepairOrder::getStatus, ORDER_STATUS_CONFIRMED)
                .set(RepairOrder::getConfirmTime, LocalDateTime.now())
                .set(RepairOrder::getScore, dto.getScore())
                .set(RepairOrder::getEvaluateContent, dto.getEvaluateContent())
                .set(RepairOrder::getUpdateTime, LocalDateTime.now()));

        if (updated != 1) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "工单状态已变化，不能确认");
        }

        // 维修工满意度统计：仅在学生确认后累计，避免未确认工单影响绩效
        repairWorkerMapper.update(null, new LambdaUpdateWrapper<RepairWorker>()
                .eq(RepairWorker::getId, order.getWorkerId())
                .setSql("finish_count = finish_count + 1")
                .setSql("score_total = score_total + " + dto.getScore())
                .set(RepairWorker::getUpdateTime, LocalDateTime.now()));
    }

    /**
     * 学生取消报修
     *
     * 规则：
     * 1. 只能取消自己的工单
     * 2. 已开始维修、已完工、已确认的工单不能取消
     */
    @Override
    public void cancelOrder(CancelRepairOrderDTO dto) {
        RepairOrder order = getOrderOrThrow(dto.getOrderId());

        if (!Objects.equals(order.getStudentId(), dto.getStudentId())) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "只能取消自己的报修工单");
        }

        if (!ORDER_STATUS_SUBMITTED.equals(order.getStatus())
                && !ORDER_STATUS_ACCEPTED.equals(order.getStatus())) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "当前工单状态不能取消");
        }

        int updated = repairOrderMapper.update(null, new LambdaUpdateWrapper<RepairOrder>()
                .eq(RepairOrder::getId, dto.getOrderId())
                .eq(RepairOrder::getStudentId, dto.getStudentId())
                .in(RepairOrder::getStatus, List.of(ORDER_STATUS_SUBMITTED, ORDER_STATUS_ACCEPTED))
                .set(RepairOrder::getStatus, ORDER_STATUS_CANCELED)
                .set(RepairOrder::getCancelReason, dto.getCancelReason())
                .set(RepairOrder::getCancelTime, LocalDateTime.now())
                .set(RepairOrder::getUpdateTime, LocalDateTime.now()));

        if (updated != 1) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "工单状态已变化，不能取消");
        }
    }

    private RepairOrder getOrderOrThrow(Long orderId) {
        RepairOrder order = repairOrderMapper.selectById(orderId);
        if (order == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "报修工单不存在");
        }
        return order;
    }

    private void validateAppointmentTime(LocalDateTime startTime, LocalDateTime endTime) {
        if (startTime == null || endTime == null) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "预约时间不能为空");
        }
        if (!startTime.isBefore(endTime)) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "预约开始时间必须早于结束时间");
        }
        if (startTime.isBefore(LocalDateTime.now())) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "不能预约过去时间");
        }
    }

    /**
     * 同一宿舍预约冲突校验
     *
     * 时间段重叠判断：
     * 已有开始时间 < 新结束时间 && 已有结束时间 > 新开始时间
     */
    private void assertNoAppointmentConflict(
            Long roomId,
            LocalDateTime startTime,
            LocalDateTime endTime,
            Long excludeOrderId
    ) {
        LambdaQueryWrapper<RepairOrder> wrapper = new LambdaQueryWrapper<RepairOrder>()
                .eq(RepairOrder::getRoomId, roomId)
                .in(RepairOrder::getStatus, ACTIVE_STATUSES)
                .lt(RepairOrder::getAppointmentStartTime, endTime)
                .gt(RepairOrder::getAppointmentEndTime, startTime);

        if (excludeOrderId != null) {
            wrapper.ne(RepairOrder::getId, excludeOrderId);
        }

        Long count = repairOrderMapper.selectCount(wrapper);
        if (count > 0) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "该宿舍预约时间段已有维修安排，请更换时间");
        }
    }

    /**
     * 维修工个人时间冲突校验
     *
     * 防止同一维修工在同一时间段接多个宿舍任务。
     */
    private void assertWorkerNoTimeConflict(
            Long workerId,
            LocalDateTime startTime,
            LocalDateTime endTime,
            Long excludeOrderId
    ) {
        LambdaQueryWrapper<RepairOrder> wrapper = new LambdaQueryWrapper<RepairOrder>()
                .eq(RepairOrder::getWorkerId, workerId)
                .in(RepairOrder::getStatus, List.of(ORDER_STATUS_ACCEPTED, ORDER_STATUS_PROCESSING))
                .lt(RepairOrder::getAppointmentStartTime, endTime)
                .gt(RepairOrder::getAppointmentEndTime, startTime);

        if (excludeOrderId != null) {
            wrapper.ne(RepairOrder::getId, excludeOrderId);
        }

        Long count = repairOrderMapper.selectCount(wrapper);
        if (count > 0) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "维修工该时间段已有任务，不能接单");
        }
    }

    private void assertWorkerOwnsOrder(RepairOrder order, Long workerId) {
        if (order.getWorkerId() == null) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "工单尚未接单");
        }
        if (!Objects.equals(order.getWorkerId(), workerId)) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "只能操作分配给自己的维修工单");
        }
    }
}
```
