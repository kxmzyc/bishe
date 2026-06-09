## 1. `BorrowOrderServiceImpl.java`

```java
package com.example.library.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.example.library.common.exception.BusinessException;
import com.example.library.dto.borrow.BorrowApplyCommand;
import com.example.library.dto.borrow.BorrowAuditCommand;
import com.example.library.dto.borrow.BorrowRenewCommand;
import com.example.library.dto.borrow.ReturnBookCommand;
import com.example.library.entity.Book;
import com.example.library.entity.BorrowOrder;
import com.example.library.entity.ReservationOrder;
import com.example.library.entity.User;
import com.example.library.enums.BorrowStatus;
import com.example.library.enums.ReservationStatus;
import com.example.library.enums.UserStatus;
import com.example.library.mapper.BookMapper;
import com.example.library.mapper.BorrowOrderMapper;
import com.example.library.mapper.ReservationOrderMapper;
import com.example.library.mapper.UserMapper;
import com.example.library.service.BorrowOrderService;
import com.example.library.service.PermissionService;
import com.example.library.service.ReservationOrderService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.time.temporal.ChronoUnit;
import java.util.List;
import java.util.Objects;

/**
 * 图书借阅核心流程：
 * 1. 用户提交借阅申请
 * 2. 管理员审核
 * 3. 审核通过后原子扣减库存
 * 4. 借阅中可续借
 * 5. 归还时结算逾期费用并释放库存
 *
 * 并发控制策略：
 * - 借阅单审核、归还、续借时使用 SELECT ... FOR UPDATE 锁定订单行
 * - 库存扣减使用 available_stock > 0 条件更新，保证并发下不会超卖
 * - 归还释放库存后触发预约队列通知，避免有预约用户时被其他用户插队借走
 */
@Service
@RequiredArgsConstructor
@Transactional(rollbackFor = Exception.class)
public class BorrowOrderServiceImpl extends ServiceImpl<BorrowOrderMapper, BorrowOrder>
        implements BorrowOrderService {

    private static final int MAX_ACTIVE_BORROW_COUNT = 5;
    private static final int MAX_RENEW_COUNT = 1;
    private static final int BORROW_DAYS = 30;
    private static final int RENEW_DAYS = 15;
    private static final int OVERDUE_FINE_CENTS_PER_DAY = 100;

    private final BookMapper bookMapper;
    private final BorrowOrderMapper borrowOrderMapper;
    private final ReservationOrderMapper reservationOrderMapper;
    private final UserMapper userMapper;
    private final PermissionService permissionService;
    private final ReservationOrderService reservationOrderService;

    /**
     * 用户申请借阅。
     *
     * 注意：
     * - 此阶段不扣减库存，只创建待审核订单
     * - 真正扣库存发生在管理员审核通过时
     * - 如果存在其他用户有效预约，则禁止普通申请插队
     */
    @Override
    public Long applyBorrow(BorrowApplyCommand command) {
        LocalDateTime now = LocalDateTime.now();

        if (command == null || command.getUserId() == null || command.getBookId() == null) {
            throw new BusinessException("借阅参数不能为空");
        }

        // 幂等控制：前端重复点击或网络重试时，使用 requestNo 返回同一张订单
        if (command.getRequestNo() != null && !command.getRequestNo().isBlank()) {
            BorrowOrder existed = borrowOrderMapper.selectOne(
                    Wrappers.<BorrowOrder>lambdaQuery()
                            .eq(BorrowOrder::getRequestNo, command.getRequestNo())
                            .last("LIMIT 1")
            );
            if (existed != null) {
                return existed.getId();
            }
        }

        User user = userMapper.selectById(command.getUserId());
        if (user == null || !Objects.equals(user.getStatus(), UserStatus.NORMAL)) {
            throw new BusinessException("用户不存在或账号状态异常，无法借阅");
        }

        Book book = bookMapper.selectById(command.getBookId());
        if (book == null || Boolean.TRUE.equals(book.getDeleted())) {
            throw new BusinessException("图书不存在或已下架");
        }

        if (book.getAvailableStock() == null || book.getAvailableStock() <= 0) {
            throw new BusinessException("当前图书暂无可借库存，请先预约");
        }

        Long activeCount = borrowOrderMapper.selectCount(
                Wrappers.<BorrowOrder>lambdaQuery()
                        .eq(BorrowOrder::getUserId, command.getUserId())
                        .in(BorrowOrder::getStatus, List.of(
                                BorrowStatus.PENDING_AUDIT,
                                BorrowStatus.BORROWING,
                                BorrowStatus.OVERDUE
                        ))
        );
        if (activeCount >= MAX_ACTIVE_BORROW_COUNT) {
            throw new BusinessException("当前用户待审核或借阅中的图书已达到上限");
        }

        Long sameBookActiveCount = borrowOrderMapper.selectCount(
                Wrappers.<BorrowOrder>lambdaQuery()
                        .eq(BorrowOrder::getUserId, command.getUserId())
                        .eq(BorrowOrder::getBookId, command.getBookId())
                        .in(BorrowOrder::getStatus, List.of(
                                BorrowStatus.PENDING_AUDIT,
                                BorrowStatus.BORROWING,
                                BorrowStatus.OVERDUE
                        ))
        );
        if (sameBookActiveCount > 0) {
            throw new BusinessException("当前用户已申请或正在借阅该图书，不能重复借阅");
        }

        Long overdueCount = borrowOrderMapper.selectCount(
                Wrappers.<BorrowOrder>lambdaQuery()
                        .eq(BorrowOrder::getUserId, command.getUserId())
                        .in(BorrowOrder::getStatus, List.of(BorrowStatus.BORROWING, BorrowStatus.OVERDUE))
                        .lt(BorrowOrder::getDueTime, now)
        );
        if (overdueCount > 0) {
            throw new BusinessException("当前用户存在逾期未还图书，请归还后再申请借阅");
        }

        /*
         * 预约优先级校验：
         * 如果该书存在有效预约，只有被通知的预约用户可以继续借阅申请。
         * 这样可以防止库存归还后，被非预约用户抢先申请。
         */
        ReservationOrder myNotifiedReservation = reservationOrderMapper.selectOne(
                Wrappers.<ReservationOrder>lambdaQuery()
                        .eq(ReservationOrder::getBookId, command.getBookId())
                        .eq(ReservationOrder::getUserId, command.getUserId())
                        .eq(ReservationOrder::getStatus, ReservationStatus.NOTIFIED)
                        .gt(ReservationOrder::getExpireTime, now)
                        .last("LIMIT 1")
        );

        if (myNotifiedReservation == null) {
            Long activeReservationCount = reservationOrderMapper.selectCount(
                    Wrappers.<ReservationOrder>lambdaQuery()
                            .eq(ReservationOrder::getBookId, command.getBookId())
                            .in(ReservationOrder::getStatus, List.of(
                                    ReservationStatus.WAITING,
                                    ReservationStatus.NOTIFIED
                            ))
            );
            if (activeReservationCount > 0) {
                throw new BusinessException("该图书存在预约队列，请等待预约用户处理");
            }
        }

        BorrowOrder order = new BorrowOrder();
        order.setRequestNo(command.getRequestNo());
        order.setOrderNo(generateBorrowOrderNo(command.getUserId()));
        order.setUserId(command.getUserId());
        order.setBookId(command.getBookId());
        order.setStatus(BorrowStatus.PENDING_AUDIT);
        order.setApplyRemark(command.getApplyRemark());
        order.setApplyTime(now);
        order.setCreateTime(now);
        order.setUpdateTime(now);
        order.setDeleted(false);

        borrowOrderMapper.insert(order);
        return order.getId();
    }

    /**
     * 管理员审核借阅单。
     *
     * 审核通过时：
     * - 校验订单状态只能从 PENDING_AUDIT -> BORROWING
     * - 原子扣减库存
     * - 如果来源于预约通知，则将预约单置为 FULFILLED
     */
    @Override
    public void auditBorrow(BorrowAuditCommand command) {
        LocalDateTime now = LocalDateTime.now();

        if (command == null || command.getOrderId() == null || command.getAuditorId() == null) {
            throw new BusinessException("审核参数不能为空");
        }

        if (!permissionService.hasRole(command.getAuditorId(), "LIBRARIAN")) {
            throw new BusinessException("当前操作人无借阅审核权限");
        }

        BorrowOrder order = borrowOrderMapper.selectOne(
                Wrappers.<BorrowOrder>lambdaQuery()
                        .eq(BorrowOrder::getId, command.getOrderId())
                        .last("FOR UPDATE")
        );
        if (order == null || Boolean.TRUE.equals(order.getDeleted())) {
            throw new BusinessException("借阅单不存在");
        }

        if (!Objects.equals(order.getStatus(), BorrowStatus.PENDING_AUDIT)) {
            throw new BusinessException("当前借阅单状态不允许审核");
        }

        if (!Boolean.TRUE.equals(command.getApproved())) {
            order.setStatus(BorrowStatus.REJECTED);
            order.setAuditUserId(command.getAuditorId());
            order.setAuditRemark(command.getAuditRemark());
            order.setAuditTime(now);
            order.setUpdateTime(now);
            borrowOrderMapper.updateById(order);
            return;
        }

        Book book = bookMapper.selectById(order.getBookId());
        if (book == null || Boolean.TRUE.equals(book.getDeleted())) {
            throw new BusinessException("图书不存在或已下架");
        }

        /*
         * 如果存在有效预约，则只有被通知的用户可以审核通过。
         * 避免管理员误操作导致绕过预约队列。
         */
        ReservationOrder myNotifiedReservation = reservationOrderMapper.selectOne(
                Wrappers.<ReservationOrder>lambdaQuery()
                        .eq(ReservationOrder::getBookId, order.getBookId())
                        .eq(ReservationOrder::getUserId, order.getUserId())
                        .eq(ReservationOrder::getStatus, ReservationStatus.NOTIFIED)
                        .gt(ReservationOrder::getExpireTime, now)
                        .last("LIMIT 1")
        );

        if (myNotifiedReservation == null) {
            Long activeReservationCount = reservationOrderMapper.selectCount(
                    Wrappers.<ReservationOrder>lambdaQuery()
                            .eq(ReservationOrder::getBookId, order.getBookId())
                            .in(ReservationOrder::getStatus, List.of(
                                    ReservationStatus.WAITING,
                                    ReservationStatus.NOTIFIED
                            ))
            );
            if (activeReservationCount > 0) {
                throw new BusinessException("该图书存在预约队列，当前用户不是可借阅预约人");
            }
        }

        /*
         * 库存原子扣减：
         * SQL 语义：
         * UPDATE book
         * SET available_stock = available_stock - 1
         * WHERE id = ? AND available_stock > 0 AND deleted = 0
         *
         * 并发下只有库存足够的事务能更新成功。
         */
        int decreaseRows = bookMapper.update(
                null,
                Wrappers.<Book>lambdaUpdate()
                        .eq(Book::getId, order.getBookId())
                        .eq(Book::getDeleted, false)
                        .gt(Book::getAvailableStock, 0)
                        .setSql("available_stock = available_stock - 1")
                        .set(Book::getUpdateTime, now)
        );
        if (decreaseRows != 1) {
            throw new BusinessException("图书库存不足，审核通过失败");
        }

        order.setStatus(BorrowStatus.BORROWING);
        order.setAuditUserId(command.getAuditorId());
        order.setAuditRemark(command.getAuditRemark());
        order.setAuditTime(now);
        order.setBorrowTime(now);
        order.setDueTime(now.plusDays(BORROW_DAYS));
        order.setRenewCount(0);
        order.setUpdateTime(now);
        borrowOrderMapper.updateById(order);

        if (myNotifiedReservation != null) {
            int fulfillRows = reservationOrderMapper.update(
                    null,
                    Wrappers.<ReservationOrder>lambdaUpdate()
                            .eq(ReservationOrder::getId, myNotifiedReservation.getId())
                            .eq(ReservationOrder::getStatus, ReservationStatus.NOTIFIED)
                            .set(ReservationOrder::getStatus, ReservationStatus.FULFILLED)
                            .set(ReservationOrder::getFulfillTime, now)
                            .set(ReservationOrder::getUpdateTime, now)
            );
            if (fulfillRows != 1) {
                throw new BusinessException("预约单状态已变化，请刷新后重试");
            }
        }
    }

    /**
     * 归还图书。
     *
     * 核心点：
     * - 锁定借阅单，避免重复归还
     * - 结算逾期罚金
     * - 释放库存
     * - 触发预约队列第一位用户通知
     */
    @Override
    public void returnBook(ReturnBookCommand command) {
        LocalDateTime now = LocalDateTime.now();

        if (command == null || command.getOrderId() == null || command.getOperatorId() == null) {
            throw new BusinessException("归还参数不能为空");
        }

        BorrowOrder order = borrowOrderMapper.selectOne(
                Wrappers.<BorrowOrder>lambdaQuery()
                        .eq(BorrowOrder::getId, command.getOrderId())
                        .last("FOR UPDATE")
        );
        if (order == null || Boolean.TRUE.equals(order.getDeleted())) {
            throw new BusinessException("借阅单不存在");
        }

        boolean selfReturn = Objects.equals(order.getUserId(), command.getOperatorId());
        boolean librarianReturn = permissionService.hasRole(command.getOperatorId(), "LIBRARIAN");
        if (!selfReturn && !librarianReturn) {
            throw new BusinessException("只能归还本人图书，管理员除外");
        }

        if (!List.of(BorrowStatus.BORROWING, BorrowStatus.OVERDUE).contains(order.getStatus())) {
            throw new BusinessException("当前借阅单状态不允许归还");
        }

        long overdueDays = 0;
        int fineCents = 0;
        if (order.getDueTime() != null && now.isAfter(order.getDueTime())) {
            overdueDays = ChronoUnit.DAYS.between(order.getDueTime().toLocalDate(), now.toLocalDate());
            if (overdueDays <= 0) {
                overdueDays = 1;
            }
            fineCents = Math.toIntExact(overdueDays * OVERDUE_FINE_CENTS_PER_DAY);
        }

        order.setStatus(BorrowStatus.RETURNED);
        order.setReturnTime(now);
        order.setOverdueDays((int) overdueDays);
        order.setFineCents(fineCents);
        order.setReturnRemark(command.getReturnRemark());
        order.setUpdateTime(now);
        borrowOrderMapper.updateById(order);

        /*
         * 释放库存时增加保护条件：
         * available_stock < total_stock，避免重复归还或脏数据导致库存超过总库存。
         */
        int increaseRows = bookMapper.update(
                null,
                Wrappers.<Book>lambdaUpdate()
                        .eq(Book::getId, order.getBookId())
                        .eq(Book::getDeleted, false)
                        .lt(Book::getAvailableStock, Book::getTotalStock)
                        .setSql("available_stock = available_stock + 1")
                        .set(Book::getUpdateTime, now)
        );
        if (increaseRows != 1) {
            throw new BusinessException("释放图书库存失败，请检查库存数据");
        }

        /*
         * 同一事务内通知预约队列第一位用户。
         * 被通知后，该用户在通知有效期内拥有优先借阅权。
         */
        reservationOrderService.notifyFirstWaiting(order.getBookId());
    }

    /**
     * 续借。
     *
     * 限制：
     * - 仅借阅中状态允许续借
     * - 已逾期不可续借
     * - 每单最多续借一次
     * - 如果该书存在等待预约，则不能续借，保护预约用户权益
     */
    @Override
    public void renewBorrow(BorrowRenewCommand command) {
        LocalDateTime now = LocalDateTime.now();

        if (command == null || command.getOrderId() == null || command.getUserId() == null) {
            throw new BusinessException("续借参数不能为空");
        }

        BorrowOrder order = borrowOrderMapper.selectOne(
                Wrappers.<BorrowOrder>lambdaQuery()
                        .eq(BorrowOrder::getId, command.getOrderId())
                        .last("FOR UPDATE")
        );
        if (order == null || Boolean.TRUE.equals(order.getDeleted())) {
            throw new BusinessException("借阅单不存在");
        }

        if (!Objects.equals(order.getUserId(), command.getUserId())) {
            throw new BusinessException("只能续借本人借阅单");
        }

        if (!Objects.equals(order.getStatus(), BorrowStatus.BORROWING)) {
            throw new BusinessException("当前借阅单状态不允许续借");
        }

        if (order.getDueTime() == null || !order.getDueTime().isAfter(now)) {
            throw new BusinessException("图书已逾期，不能续借");
        }

        if (order.getRenewCount() != null && order.getRenewCount() >= MAX_RENEW_COUNT) {
            throw new BusinessException("该借阅单已达到最大续借次数");
        }

        Long waitingReservationCount = reservationOrderMapper.selectCount(
                Wrappers.<ReservationOrder>lambdaQuery()
                        .eq(ReservationOrder::getBookId, order.getBookId())
                        .in(ReservationOrder::getStatus, List.of(
                                ReservationStatus.WAITING,
                                ReservationStatus.NOTIFIED
                        ))
        );
        if (waitingReservationCount > 0) {
            throw new BusinessException("该图书已有其他用户预约，不能续借");
        }

        order.setDueTime(order.getDueTime().plusDays(RENEW_DAYS));
        order.setRenewCount(order.getRenewCount() == null ? 1 : order.getRenewCount() + 1);
        order.setRenewTime(now);
        order.setUpdateTime(now);
        borrowOrderMapper.updateById(order);
    }

    private String generateBorrowOrderNo(Long userId) {
        return "BO" + System.currentTimeMillis() + userId;
    }
}
```

---

## 2. `ReservationOrderServiceImpl.java`

```java
package com.example.library.service.impl;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.example.library.common.exception.BusinessException;
import com.example.library.dto.reservation.CancelReservationCommand;
import com.example.library.dto.reservation.CreateReservationCommand;
import com.example.library.entity.Book;
import com.example.library.entity.BorrowOrder;
import com.example.library.entity.ReservationOrder;
import com.example.library.entity.User;
import com.example.library.enums.BorrowStatus;
import com.example.library.enums.ReservationStatus;
import com.example.library.enums.UserStatus;
import com.example.library.mapper.BookMapper;
import com.example.library.mapper.BorrowOrderMapper;
import com.example.library.mapper.ReservationOrderMapper;
import com.example.library.mapper.UserMapper;
import com.example.library.service.PermissionService;
import com.example.library.service.ReservationOrderService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Objects;
import java.util.stream.Collectors;

/**
 * 图书预约核心流程：
 * 1. 无库存时用户创建预约
 * 2. 归还图书后通知预约队列第一位用户
 * 3. 通知超时后释放资格，继续通知下一位
 * 4. 用户可取消自己的预约，管理员可强制取消
 *
 * 并发控制策略：
 * - 创建预约时锁定图书行，避免库存刚释放时仍创建无意义预约
 * - 通知预约时锁定图书行和预约行，避免多个归还事务重复通知同一批预约
 * - 预约状态严格流转：WAITING -> NOTIFIED -> FULFILLED / EXPIRED / CANCELLED
 */
@Service
@RequiredArgsConstructor
@Transactional(rollbackFor = Exception.class)
public class ReservationOrderServiceImpl extends ServiceImpl<ReservationOrderMapper, ReservationOrder>
        implements ReservationOrderService {

    private static final int MAX_ACTIVE_RESERVATION_COUNT = 3;
    private static final int NOTIFY_EXPIRE_HOURS = 24;

    private final BookMapper bookMapper;
    private final UserMapper userMapper;
    private final BorrowOrderMapper borrowOrderMapper;
    private final ReservationOrderMapper reservationOrderMapper;
    private final PermissionService permissionService;

    /**
     * 创建预约单。
     *
     * 预约规则：
     * - 用户状态正常
     * - 图书存在且无可借库存
     * - 用户没有正在借阅或申请同一本书
     * - 用户没有同一本书的有效预约
     * - 用户有效预约数量不能超过限制
     */
    @Override
    public Long createReservation(CreateReservationCommand command) {
        LocalDateTime now = LocalDateTime.now();

        if (command == null || command.getUserId() == null || command.getBookId() == null) {
            throw new BusinessException("预约参数不能为空");
        }

        User user = userMapper.selectById(command.getUserId());
        if (user == null || !Objects.equals(user.getStatus(), UserStatus.NORMAL)) {
            throw new BusinessException("用户不存在或账号状态异常，无法预约");
        }

        /*
         * 锁定图书行：
         * 防止并发场景下，一边归还释放库存，一边用户仍然创建预约。
         * 如果锁内发现已有库存，应提示用户直接借阅。
         */
        Book book = bookMapper.selectOne(
                Wrappers.<Book>lambdaQuery()
                        .eq(Book::getId, command.getBookId())
                        .eq(Book::getDeleted, false)
                        .last("FOR UPDATE")
        );
        if (book == null) {
            throw new BusinessException("图书不存在或已下架");
        }

        if (book.getAvailableStock() != null && book.getAvailableStock() > 0) {
            throw new BusinessException("当前图书已有可借库存，请直接申请借阅");
        }

        Long activeBorrowCount = borrowOrderMapper.selectCount(
                Wrappers.<BorrowOrder>lambdaQuery()
                        .eq(BorrowOrder::getUserId, command.getUserId())
                        .eq(BorrowOrder::getBookId, command.getBookId())
                        .in(BorrowOrder::getStatus, List.of(
                                BorrowStatus.PENDING_AUDIT,
                                BorrowStatus.BORROWING,
                                BorrowStatus.OVERDUE
                        ))
        );
        if (activeBorrowCount > 0) {
            throw new BusinessException("当前用户已申请或正在借阅该图书，不能预约");
        }

        Long sameBookReservationCount = reservationOrderMapper.selectCount(
                Wrappers.<ReservationOrder>lambdaQuery()
                        .eq(ReservationOrder::getUserId, command.getUserId())
                        .eq(ReservationOrder::getBookId, command.getBookId())
                        .in(ReservationOrder::getStatus, List.of(
                                ReservationStatus.WAITING,
                                ReservationStatus.NOTIFIED
                        ))
        );
        if (sameBookReservationCount > 0) {
            throw new BusinessException("当前用户已预约该图书，请勿重复预约");
        }

        Long activeReservationCount = reservationOrderMapper.selectCount(
                Wrappers.<ReservationOrder>lambdaQuery()
                        .eq(ReservationOrder::getUserId, command.getUserId())
                        .in(ReservationOrder::getStatus, List.of(
                                ReservationStatus.WAITING,
                                ReservationStatus.NOTIFIED
                        ))
        );
        if (activeReservationCount >= MAX_ACTIVE_RESERVATION_COUNT) {
            throw new BusinessException("当前用户有效预约数量已达到上限");
        }

        /*
         * 计算排队序号。
         * 在真实项目中建议对 book_id + status 建索引，
         * 并增加唯一约束或使用单独队列表避免极端并发下 queueNo 重复。
         * 当前方法通过图书行锁降低同一本书预约并发冲突。
         */
        Long waitingCount = reservationOrderMapper.selectCount(
                Wrappers.<ReservationOrder>lambdaQuery()
                        .eq(ReservationOrder::getBookId, command.getBookId())
                        .in(ReservationOrder::getStatus, List.of(
                                ReservationStatus.WAITING,
                                ReservationStatus.NOTIFIED
                        ))
        );

        ReservationOrder reservation = new ReservationOrder();
        reservation.setReservationNo(generateReservationNo(command.getUserId()));
        reservation.setUserId(command.getUserId());
        reservation.setBookId(command.getBookId());
        reservation.setStatus(ReservationStatus.WAITING);
        reservation.setQueueNo(waitingCount.intValue() + 1);
        reservation.setRemark(command.getRemark());
        reservation.setCreateTime(now);
        reservation.setUpdateTime(now);
        reservation.setDeleted(false);

        reservationOrderMapper.insert(reservation);
        return reservation.getId();
    }

    /**
     * 取消预约。
     *
     * 权限边界：
     * - 用户只能取消自己的预约
     * - 管理员可以取消任意预约
     *
     * 状态边界：
     * - WAITING、NOTIFIED 可取消
     * - FULFILLED、EXPIRED、CANCELLED 不可重复取消
     */
    @Override
    public void cancelReservation(CancelReservationCommand command) {
        LocalDateTime now = LocalDateTime.now();

        if (command == null || command.getReservationId() == null || command.getOperatorId() == null) {
            throw new BusinessException("取消预约参数不能为空");
        }

        ReservationOrder reservation = reservationOrderMapper.selectOne(
                Wrappers.<ReservationOrder>lambdaQuery()
                        .eq(ReservationOrder::getId, command.getReservationId())
                        .last("FOR UPDATE")
        );
        if (reservation == null || Boolean.TRUE.equals(reservation.getDeleted())) {
            throw new BusinessException("预约单不存在");
        }

        boolean owner = Objects.equals(reservation.getUserId(), command.getOperatorId());
        boolean librarian = permissionService.hasRole(command.getOperatorId(), "LIBRARIAN");
        if (!owner && !librarian) {
            throw new BusinessException("只能取消自己的预约，管理员除外");
        }

        if (!List.of(ReservationStatus.WAITING, ReservationStatus.NOTIFIED).contains(reservation.getStatus())) {
            throw new BusinessException("当前预约状态不允许取消");
        }

        reservation.setStatus(ReservationStatus.CANCELLED);
        reservation.setCancelUserId(command.getOperatorId());
        reservation.setCancelReason(command.getCancelReason());
        reservation.setCancelTime(now);
        reservation.setUpdateTime(now);
        reservationOrderMapper.updateById(reservation);

        /*
         * 如果取消的是已通知用户，并且图书当前有可借库存，
         * 立即尝试通知下一个等待用户，避免库存长期闲置。
         */
        if (Objects.equals(reservation.getStatus(), ReservationStatus.NOTIFIED)) {
            notifyFirstWaiting(reservation.getBookId());
        }
    }

    /**
     * 通知等待队列中的第一位用户。
     *
     * 调用场景：
     * - 用户归还图书释放库存后
     * - 已通知预约超时后
     * - 已通知预约被取消后
     */
    @Override
    public void notifyFirstWaiting(Long bookId) {
        LocalDateTime now = LocalDateTime.now();

        if (bookId == null) {
            throw new BusinessException("图书ID不能为空");
        }

        /*
         * 锁定图书行：
         * 避免多个归还事务同时读取库存并重复通知多个预约用户。
         */
        Book book = bookMapper.selectOne(
                Wrappers.<Book>lambdaQuery()
                        .eq(Book::getId, bookId)
                        .eq(Book::getDeleted, false)
                        .last("FOR UPDATE")
        );
        if (book == null) {
            throw new BusinessException("图书不存在或已下架");
        }

        if (book.getAvailableStock() == null || book.getAvailableStock() <= 0) {
            return;
        }

        /*
         * 如果已经存在有效通知，则不能继续通知下一位。
         * 一个可借库存同一时间只对应一个预约资格。
         */
        Long notifiedCount = reservationOrderMapper.selectCount(
                Wrappers.<ReservationOrder>lambdaQuery()
                        .eq(ReservationOrder::getBookId, bookId)
                        .eq(ReservationOrder::getStatus, ReservationStatus.NOTIFIED)
                        .gt(ReservationOrder::getExpireTime, now)
        );
        if (notifiedCount > 0) {
            return;
        }

        ReservationOrder firstWaiting = reservationOrderMapper.selectOne(
                Wrappers.<ReservationOrder>lambdaQuery()
                        .eq(ReservationOrder::getBookId, bookId)
                        .eq(ReservationOrder::getStatus, ReservationStatus.WAITING)
                        .orderByAsc(ReservationOrder::getCreateTime)
                        .last("LIMIT 1 FOR UPDATE")
        );
        if (firstWaiting == null) {
            return;
        }

        int updateRows = reservationOrderMapper.update(
                null,
                Wrappers.<ReservationOrder>lambdaUpdate()
                        .eq(ReservationOrder::getId, firstWaiting.getId())
                        .eq(ReservationOrder::getStatus, ReservationStatus.WAITING)
                        .set(ReservationOrder::getStatus, ReservationStatus.NOTIFIED)
                        .set(ReservationOrder::getNotifyTime, now)
                        .set(ReservationOrder::getExpireTime, now.plusHours(NOTIFY_EXPIRE_HOURS))
                        .set(ReservationOrder::getUpdateTime, now)
        );
        if (updateRows != 1) {
            throw new BusinessException("预约通知失败，预约状态已变化");
        }

        /*
         * 此处真实项目可投递消息：
         * - 站内信
         * - 短信
         * - 邮件
         * - WebSocket
         *
         * 这里不直接写 MQ 代码，保持 Service 核心流程可落地。
         */
    }

    /**
     * 处理超时未借阅的预约通知。
     *
     * 建议由定时任务调用：
     * - 每 5 分钟扫描一次
     * - 将过期 NOTIFIED 改为 EXPIRED
     * - 对相关图书继续通知下一位等待用户
     */
    @Override
    @Transactional(rollbackFor = Exception.class, propagation = Propagation.REQUIRES_NEW)
    public int expireTimeoutReservations() {
        LocalDateTime now = LocalDateTime.now();

        List<ReservationOrder> expiredList = reservationOrderMapper.selectList(
                Wrappers.<ReservationOrder>lambdaQuery()
                        .eq(ReservationOrder::getStatus, ReservationStatus.NOTIFIED)
                        .le(ReservationOrder::getExpireTime, now)
        );

        if (expiredList.isEmpty()) {
            return 0;
        }

        int expiredCount = 0;

        for (ReservationOrder reservation : expiredList) {
            int updateRows = reservationOrderMapper.update(
                    null,
                    Wrappers.<ReservationOrder>lambdaUpdate()
                            .eq(ReservationOrder::getId, reservation.getId())
                            .eq(ReservationOrder::getStatus, ReservationStatus.NOTIFIED)
                            .le(ReservationOrder::getExpireTime, now)
                            .set(ReservationOrder::getStatus, ReservationStatus.EXPIRED)
                            .set(ReservationOrder::getExpireHandleTime, now)
                            .set(ReservationOrder::getUpdateTime, now)
            );
            expiredCount += updateRows;
        }

        List<Long> bookIds = expiredList.stream()
                .map(ReservationOrder::getBookId)
                .distinct()
                .collect(Collectors.toList());

        /*
         * 对每本书继续通知下一位。
         * notifyFirstWaiting 内部会再次校验库存和有效通知，保证安全。
         */
        for (Long bookId : bookIds) {
            notifyFirstWaiting(bookId);
        }

        return expiredCount;
    }

    private String generateReservationNo(Long userId) {
        return "RO" + System.currentTimeMillis() + userId;
    }
}
```
