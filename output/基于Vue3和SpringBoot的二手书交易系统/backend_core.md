## 1. `BookListingServiceImpl.java`

```java
package com.example.usedbook.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.baomidou.mybatisplus.core.toolkit.IdWorker;
import com.example.usedbook.domain.dto.AuditBookListingCmd;
import com.example.usedbook.domain.dto.CreateBookListingCmd;
import com.example.usedbook.domain.dto.UpdateBookStockCmd;
import com.example.usedbook.domain.entity.BookListing;
import com.example.usedbook.domain.entity.User;
import com.example.usedbook.domain.enums.BookListingStatus;
import com.example.usedbook.domain.enums.UserRole;
import com.example.usedbook.exception.BusinessException;
import com.example.usedbook.mapper.BookListingMapper;
import com.example.usedbook.mapper.UserMapper;
import com.example.usedbook.service.BookListingService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.Objects;

/**
 * 二手书商品发布、审核、上下架、库存调整核心业务
 *
 * 关键复杂点：
 * 1. 发布审核流：DRAFT -> PENDING_REVIEW -> ON_SALE / REJECTED
 * 2. 权限边界：卖家只能操作自己的书籍，管理员才能审核
 * 3. 库存边界：总库存不能小于已售库存
 * 4. 并发控制：库存调整使用 version 乐观锁，避免并发覆盖
 */
@Service
@RequiredArgsConstructor
@Transactional(rollbackFor = Exception.class)
public class BookListingServiceImpl implements BookListingService {

    private final BookListingMapper bookListingMapper;
    private final UserMapper userMapper;

    /**
     * 卖家创建二手书发布草稿
     */
    @Override
    public Long createDraft(Long sellerId, CreateBookListingCmd cmd) {
        User seller = mustGetUser(sellerId);

        if (!Objects.equals(seller.getRole(), UserRole.SELLER)
                && !Objects.equals(seller.getRole(), UserRole.ADMIN)) {
            throw new BusinessException("只有卖家或管理员可以发布二手书");
        }

        if (cmd.getTitle() == null || cmd.getTitle().isBlank()) {
            throw new BusinessException("书名不能为空");
        }
        if (cmd.getIsbn() == null || cmd.getIsbn().isBlank()) {
            throw new BusinessException("ISBN不能为空");
        }
        if (cmd.getPrice() == null || cmd.getPrice().compareTo(BigDecimal.ZERO) <= 0) {
            throw new BusinessException("售价必须大于0");
        }
        if (cmd.getOriginalPrice() != null
                && cmd.getOriginalPrice().compareTo(BigDecimal.ZERO) > 0
                && cmd.getPrice().compareTo(cmd.getOriginalPrice()) > 0) {
            throw new BusinessException("二手售价不能高于原价");
        }
        if (cmd.getTotalStock() == null || cmd.getTotalStock() <= 0) {
            throw new BusinessException("库存必须大于0");
        }
        if (cmd.getConditionLevel() == null || cmd.getConditionLevel() < 1 || cmd.getConditionLevel() > 5) {
            throw new BusinessException("成色等级必须在1到5之间");
        }

        LocalDateTime now = LocalDateTime.now();

        BookListing listing = new BookListing();
        listing.setId(IdWorker.getId());
        listing.setSellerId(sellerId);
        listing.setTitle(cmd.getTitle().trim());
        listing.setAuthor(cmd.getAuthor());
        listing.setIsbn(cmd.getIsbn().trim());
        listing.setCategoryId(cmd.getCategoryId());
        listing.setDescription(cmd.getDescription());
        listing.setCoverUrl(cmd.getCoverUrl());
        listing.setPrice(cmd.getPrice());
        listing.setOriginalPrice(cmd.getOriginalPrice());
        listing.setConditionLevel(cmd.getConditionLevel());
        listing.setTotalStock(cmd.getTotalStock());
        listing.setAvailableStock(cmd.getTotalStock());
        listing.setSoldStock(0);
        listing.setStatus(BookListingStatus.DRAFT);
        listing.setAuditReason(null);
        listing.setAuditUserId(null);
        listing.setAuditTime(null);
        listing.setVersion(0);
        listing.setCreateTime(now);
        listing.setUpdateTime(now);

        bookListingMapper.insert(listing);
        return listing.getId();
    }

    /**
     * 卖家提交审核
     *
     * 状态机：
     * DRAFT / REJECTED / OFF_SHELF -> PENDING_REVIEW
     */
    @Override
    public void submitForAudit(Long sellerId, Long listingId) {
        BookListing listing = mustGetListing(listingId);
        assertOwner(sellerId, listing);

        if (!Objects.equals(listing.getStatus(), BookListingStatus.DRAFT)
                && !Objects.equals(listing.getStatus(), BookListingStatus.REJECTED)
                && !Objects.equals(listing.getStatus(), BookListingStatus.OFF_SHELF)) {
            throw new BusinessException("当前状态不允许提交审核");
        }

        if (listing.getPrice() == null || listing.getPrice().compareTo(BigDecimal.ZERO) <= 0) {
            throw new BusinessException("售价异常，不能提交审核");
        }
        if (listing.getTotalStock() == null || listing.getTotalStock() <= 0) {
            throw new BusinessException("库存异常，不能提交审核");
        }
        if (listing.getAvailableStock() == null || listing.getAvailableStock() <= 0) {
            throw new BusinessException("可售库存不足，不能提交审核");
        }
        if (listing.getCoverUrl() == null || listing.getCoverUrl().isBlank()) {
            throw new BusinessException("请上传图书封面后再提交审核");
        }

        int updated = bookListingMapper.update(
                null,
                new LambdaUpdateWrapper<BookListing>()
                        .eq(BookListing::getId, listingId)
                        .eq(BookListing::getSellerId, sellerId)
                        .in(BookListing::getStatus,
                                BookListingStatus.DRAFT,
                                BookListingStatus.REJECTED,
                                BookListingStatus.OFF_SHELF)
                        .set(BookListing::getStatus, BookListingStatus.PENDING_REVIEW)
                        .set(BookListing::getAuditReason, null)
                        .set(BookListing::getAuditUserId, null)
                        .set(BookListing::getAuditTime, null)
                        .set(BookListing::getUpdateTime, LocalDateTime.now())
        );

        if (updated == 0) {
            throw new BusinessException("提交审核失败，请刷新后重试");
        }
    }

    /**
     * 管理员审核二手书
     *
     * 状态机：
     * PENDING_REVIEW -> ON_SALE
     * PENDING_REVIEW -> REJECTED
     */
    @Override
    public void audit(Long adminId, AuditBookListingCmd cmd) {
        User admin = mustGetUser(adminId);
        if (!Objects.equals(admin.getRole(), UserRole.ADMIN)) {
            throw new BusinessException("只有管理员可以审核二手书");
        }

        BookListing listing = mustGetListing(cmd.getListingId());

        if (!Objects.equals(listing.getStatus(), BookListingStatus.PENDING_REVIEW)) {
            throw new BusinessException("只有待审核状态的二手书可以审核");
        }

        if (Boolean.TRUE.equals(cmd.getApproved())) {
            if (listing.getAvailableStock() == null || listing.getAvailableStock() <= 0) {
                throw new BusinessException("可售库存不足，不能审核通过");
            }

            int updated = bookListingMapper.update(
                    null,
                    new LambdaUpdateWrapper<BookListing>()
                            .eq(BookListing::getId, cmd.getListingId())
                            .eq(BookListing::getStatus, BookListingStatus.PENDING_REVIEW)
                            .set(BookListing::getStatus, BookListingStatus.ON_SALE)
                            .set(BookListing::getAuditUserId, adminId)
                            .set(BookListing::getAuditTime, LocalDateTime.now())
                            .set(BookListing::getAuditReason, null)
                            .set(BookListing::getUpdateTime, LocalDateTime.now())
            );

            if (updated == 0) {
                throw new BusinessException("审核通过失败，数据状态已变化");
            }
        } else {
            if (cmd.getRejectReason() == null || cmd.getRejectReason().isBlank()) {
                throw new BusinessException("审核拒绝时必须填写拒绝原因");
            }

            int updated = bookListingMapper.update(
                    null,
                    new LambdaUpdateWrapper<BookListing>()
                            .eq(BookListing::getId, cmd.getListingId())
                            .eq(BookListing::getStatus, BookListingStatus.PENDING_REVIEW)
                            .set(BookListing::getStatus, BookListingStatus.REJECTED)
                            .set(BookListing::getAuditUserId, adminId)
                            .set(BookListing::getAuditTime, LocalDateTime.now())
                            .set(BookListing::getAuditReason, cmd.getRejectReason().trim())
                            .set(BookListing::getUpdateTime, LocalDateTime.now())
            );

            if (updated == 0) {
                throw new BusinessException("审核拒绝失败，数据状态已变化");
            }
        }
    }

    /**
     * 卖家主动下架
     *
     * 注意：
     * 已生成订单不受影响，只是不允许继续下单。
     */
    @Override
    public void offShelf(Long operatorId, Long listingId) {
        BookListing listing = mustGetListing(listingId);
        User operator = mustGetUser(operatorId);

        boolean isOwner = Objects.equals(listing.getSellerId(), operatorId);
        boolean isAdmin = Objects.equals(operator.getRole(), UserRole.ADMIN);

        if (!isOwner && !isAdmin) {
            throw new BusinessException("无权下架该二手书");
        }

        if (!Objects.equals(listing.getStatus(), BookListingStatus.ON_SALE)
                && !Objects.equals(listing.getStatus(), BookListingStatus.PENDING_REVIEW)) {
            throw new BusinessException("当前状态不允许下架");
        }

        int updated = bookListingMapper.update(
                null,
                new LambdaUpdateWrapper<BookListing>()
                        .eq(BookListing::getId, listingId)
                        .in(BookListing::getStatus,
                                BookListingStatus.ON_SALE,
                                BookListingStatus.PENDING_REVIEW)
                        .set(BookListing::getStatus, BookListingStatus.OFF_SHELF)
                        .set(BookListing::getUpdateTime, LocalDateTime.now())
        );

        if (updated == 0) {
            throw new BusinessException("下架失败，请刷新后重试");
        }
    }

    /**
     * 卖家调整库存
     *
     * 并发控制：
     * 1. 前端传入期望总库存
     * 2. 后端校验新总库存不能小于已售库存
     * 3. update 条件中带 version，避免两个卖家后台页面同时修改造成覆盖
     */
    @Override
    public void updateStock(Long sellerId, UpdateBookStockCmd cmd) {
        BookListing listing = mustGetListing(cmd.getListingId());
        assertOwner(sellerId, listing);

        if (cmd.getNewTotalStock() == null || cmd.getNewTotalStock() < 0) {
            throw new BusinessException("库存不能小于0");
        }

        int soldStock = listing.getSoldStock() == null ? 0 : listing.getSoldStock();

        if (cmd.getNewTotalStock() < soldStock) {
            throw new BusinessException("总库存不能小于已售库存");
        }

        int newAvailableStock = cmd.getNewTotalStock() - soldStock;

        BookListingStatus targetStatus = listing.getStatus();

        /*
         * 如果商品已上架但库存被调为0，则自动售罄；
         * 如果商品售罄后补库存，则恢复上架。
         */
        if (Objects.equals(listing.getStatus(), BookListingStatus.ON_SALE) && newAvailableStock == 0) {
            targetStatus = BookListingStatus.SOLD_OUT;
        } else if (Objects.equals(listing.getStatus(), BookListingStatus.SOLD_OUT) && newAvailableStock > 0) {
            targetStatus = BookListingStatus.ON_SALE;
        }

        int updated = bookListingMapper.update(
                null,
                new LambdaUpdateWrapper<BookListing>()
                        .eq(BookListing::getId, cmd.getListingId())
                        .eq(BookListing::getSellerId, sellerId)
                        .eq(BookListing::getVersion, listing.getVersion())
                        .notIn(BookListing::getStatus,
                                BookListingStatus.DELETED,
                                BookListingStatus.PENDING_REVIEW)
                        .set(BookListing::getTotalStock, cmd.getNewTotalStock())
                        .set(BookListing::getAvailableStock, newAvailableStock)
                        .set(BookListing::getStatus, targetStatus)
                        .set(BookListing::getVersion, listing.getVersion() + 1)
                        .set(BookListing::getUpdateTime, LocalDateTime.now())
        );

        if (updated == 0) {
            throw new BusinessException("库存调整失败，数据已被其他操作修改，请刷新后重试");
        }
    }

    /**
     * 卖家删除草稿或已拒绝商品
     *
     * 真实项目中一般逻辑删除，避免订单历史无法追溯。
     */
    @Override
    public void deleteListing(Long sellerId, Long listingId) {
        BookListing listing = mustGetListing(listingId);
        assertOwner(sellerId, listing);

        if (!Objects.equals(listing.getStatus(), BookListingStatus.DRAFT)
                && !Objects.equals(listing.getStatus(), BookListingStatus.REJECTED)
                && !Objects.equals(listing.getStatus(), BookListingStatus.OFF_SHELF)) {
            throw new BusinessException("当前状态不允许删除");
        }

        if (listing.getSoldStock() != null && listing.getSoldStock() > 0) {
            throw new BusinessException("已有成交记录，不能删除，只能下架");
        }

        int updated = bookListingMapper.update(
                null,
                new LambdaUpdateWrapper<BookListing>()
                        .eq(BookListing::getId, listingId)
                        .eq(BookListing::getSellerId, sellerId)
                        .in(BookListing::getStatus,
                                BookListingStatus.DRAFT,
                                BookListingStatus.REJECTED,
                                BookListingStatus.OFF_SHELF)
                        .eq(BookListing::getSoldStock, 0)
                        .set(BookListing::getStatus, BookListingStatus.DELETED)
                        .set(BookListing::getUpdateTime, LocalDateTime.now())
        );

        if (updated == 0) {
            throw new BusinessException("删除失败，请刷新后重试");
        }
    }

    private User mustGetUser(Long userId) {
        if (userId == null) {
            throw new BusinessException("用户ID不能为空");
        }

        User user = userMapper.selectById(userId);
        if (user == null) {
            throw new BusinessException("用户不存在");
        }

        if (Boolean.FALSE.equals(user.getEnabled())) {
            throw new BusinessException("用户已被禁用");
        }

        return user;
    }

    private BookListing mustGetListing(Long listingId) {
        if (listingId == null) {
            throw new BusinessException("二手书ID不能为空");
        }

        BookListing listing = bookListingMapper.selectOne(
                new LambdaQueryWrapper<BookListing>()
                        .eq(BookListing::getId, listingId)
                        .ne(BookListing::getStatus, BookListingStatus.DELETED)
                        .last("limit 1")
        );

        if (listing == null) {
            throw new BusinessException("二手书不存在");
        }

        return listing;
    }

    private void assertOwner(Long sellerId, BookListing listing) {
        if (!Objects.equals(listing.getSellerId(), sellerId)) {
            throw new BusinessException("只能操作自己发布的二手书");
        }
    }
}
```

---

## 2. `TradeOrderServiceImpl.java`

```java
package com.example.usedbook.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.baomidou.mybatisplus.core.toolkit.IdWorker;
import com.example.usedbook.domain.dto.CancelOrderCmd;
import com.example.usedbook.domain.dto.CreateOrderCmd;
import com.example.usedbook.domain.dto.PayOrderCmd;
import com.example.usedbook.domain.dto.ReviewRefundCmd;
import com.example.usedbook.domain.dto.ShipOrderCmd;
import com.example.usedbook.domain.entity.BookListing;
import com.example.usedbook.domain.entity.OrderItem;
import com.example.usedbook.domain.entity.TradeOrder;
import com.example.usedbook.domain.entity.User;
import com.example.usedbook.domain.enums.BookListingStatus;
import com.example.usedbook.domain.enums.OrderStatus;
import com.example.usedbook.domain.enums.PayType;
import com.example.usedbook.domain.enums.RefundStatus;
import com.example.usedbook.domain.enums.UserRole;
import com.example.usedbook.exception.BusinessException;
import com.example.usedbook.mapper.BookListingMapper;
import com.example.usedbook.mapper.OrderItemMapper;
import com.example.usedbook.mapper.TradeOrderMapper;
import com.example.usedbook.mapper.UserMapper;
import com.example.usedbook.service.TradeOrderService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.Objects;

/**
 * 二手书交易订单核心业务
 *
 * 关键复杂点：
 * 1. 下单时原子扣减库存，避免超卖
 * 2. 订单状态机严格流转
 * 3. 买家、卖家、管理员权限隔离
 * 4. 取消订单恢复库存
 * 5. 支付、发货、确认收货、退款审核全流程
 */
@Service
@RequiredArgsConstructor
@Transactional(rollbackFor = Exception.class)
public class TradeOrderServiceImpl implements TradeOrderService {

    private final TradeOrderMapper tradeOrderMapper;
    private final OrderItemMapper orderItemMapper;
    private final BookListingMapper bookListingMapper;
    private final UserMapper userMapper;

    /**
     * 买家创建订单
     *
     * 状态机：
     * 无 -> CREATED
     *
     * 并发控制：
     * 使用 SQL 条件 available_stock >= quantity 原子扣减库存。
     * 即使多个用户同时购买同一本书，也只有库存充足的请求能扣减成功。
     */
    @Override
    public Long createOrder(Long buyerId, CreateOrderCmd cmd) {
        User buyer = mustGetUser(buyerId);

        if (!Objects.equals(buyer.getRole(), UserRole.BUYER)
                && !Objects.equals(buyer.getRole(), UserRole.ADMIN)) {
            throw new BusinessException("只有买家可以下单");
        }

        if (cmd.getListingId() == null) {
            throw new BusinessException("二手书ID不能为空");
        }
        if (cmd.getQuantity() == null || cmd.getQuantity() <= 0) {
            throw new BusinessException("购买数量必须大于0");
        }
        if (cmd.getReceiverName() == null || cmd.getReceiverName().isBlank()) {
            throw new BusinessException("收货人不能为空");
        }
        if (cmd.getReceiverPhone() == null || cmd.getReceiverPhone().isBlank()) {
            throw new BusinessException("收货手机号不能为空");
        }
        if (cmd.getReceiverAddress() == null || cmd.getReceiverAddress().isBlank()) {
            throw new BusinessException("收货地址不能为空");
        }

        BookListing listing = bookListingMapper.selectById(cmd.getListingId());
        if (listing == null || Objects.equals(listing.getStatus(), BookListingStatus.DELETED)) {
            throw new BusinessException("二手书不存在");
        }

        if (!Objects.equals(listing.getStatus(), BookListingStatus.ON_SALE)) {
            throw new BusinessException("该二手书未上架，无法购买");
        }

        if (Objects.equals(listing.getSellerId(), buyerId)) {
            throw new BusinessException("不能购买自己发布的二手书");
        }

        if (listing.getAvailableStock() == null || listing.getAvailableStock() < cmd.getQuantity()) {
            throw new BusinessException("库存不足");
        }

        BigDecimal unitPrice = listing.getPrice();
        BigDecimal totalAmount = unitPrice.multiply(BigDecimal.valueOf(cmd.getQuantity()));

        LocalDateTime now = LocalDateTime.now();

        /*
         * 原子扣减库存：
         * 1. 条件限制 status = ON_SALE
         * 2. 条件限制 available_stock >= quantity
         * 3. 同时增加 sold_stock
         * 4. 扣完后如果库存为0，由后续条件更新为 SOLD_OUT
         */
        int stockUpdated = bookListingMapper.update(
                null,
                new LambdaUpdateWrapper<BookListing>()
                        .eq(BookListing::getId, listing.getId())
                        .eq(BookListing::getStatus, BookListingStatus.ON_SALE)
                        .ge(BookListing::getAvailableStock, cmd.getQuantity())
                        .setSql("available_stock = available_stock - " + cmd.getQuantity())
                        .setSql("sold_stock = sold_stock + " + cmd.getQuantity())
                        .set(BookListing::getUpdateTime, now)
        );

        if (stockUpdated == 0) {
            throw new BusinessException("库存不足或商品状态已变化，请重新下单");
        }

        /*
         * 如果扣减后库存为0，标记为售罄。
         * 此处不影响订单创建，且条件限定 available_stock = 0，避免误改。
         */
        bookListingMapper.update(
                null,
                new LambdaUpdateWrapper<BookListing>()
                        .eq(BookListing::getId, listing.getId())
                        .eq(BookListing::getStatus, BookListingStatus.ON_SALE)
                        .eq(BookListing::getAvailableStock, 0)
                        .set(BookListing::getStatus, BookListingStatus.SOLD_OUT)
                        .set(BookListing::getUpdateTime, now)
        );

        Long orderId = IdWorker.getId();

        TradeOrder order = new TradeOrder();
        order.setId(orderId);
        order.setOrderNo(generateOrderNo(orderId));
        order.setBuyerId(buyerId);
        order.setSellerId(listing.getSellerId());
        order.setListingId(listing.getId());
        order.setStatus(OrderStatus.CREATED);
        order.setRefundStatus(RefundStatus.NONE);
        order.setPayType(null);
        order.setPayTime(null);
        order.setShipTime(null);
        order.setReceiveTime(null);
        order.setCancelTime(null);
        order.setTotalAmount(totalAmount);
        order.setPayAmount(totalAmount);
        order.setReceiverName(cmd.getReceiverName().trim());
        order.setReceiverPhone(cmd.getReceiverPhone().trim());
        order.setReceiverAddress(cmd.getReceiverAddress().trim());
        order.setBuyerRemark(cmd.getBuyerRemark());
        order.setCancelReason(null);
        order.setRefundReason(null);
        order.setRefundReviewReason(null);
        order.setVersion(0);
        order.setCreateTime(now);
        order.setUpdateTime(now);

        tradeOrderMapper.insert(order);

        OrderItem item = new OrderItem();
        item.setId(IdWorker.getId());
        item.setOrderId(orderId);
        item.setListingId(listing.getId());
        item.setBookTitle listingTitleSafe(listing.getTitle());
        item.setBookIsbn(listing.getIsbn());
        item.setBookCoverUrl(listing.getCoverUrl());
        item.setUnitPrice(unitPrice);
        item.setQuantity(cmd.getQuantity());
        item.setTotalAmount(totalAmount);
        item.setCreateTime(now);

        orderItemMapper.insert(item);

        return orderId;
    }

    /**
     * 买家支付订单
     *
     * 状态机：
     * CREATED -> PAID
     */
    @Override
    public void payOrder(Long buyerId, PayOrderCmd cmd) {
        TradeOrder order = mustGetOrder(cmd.getOrderId());

        assertBuyer(buyerId, order);

        if (!Objects.equals(order.getStatus(), OrderStatus.CREATED)) {
            throw new BusinessException("只有待支付订单可以支付");
        }

        if (cmd.getPayAmount() == null || cmd.getPayAmount().compareTo(order.getPayAmount()) != 0) {
            throw new BusinessException("支付金额与订单金额不一致");
        }

        if (cmd.getPayType() == null
                || (!Objects.equals(cmd.getPayType(), PayType.ALIPAY)
                && !Objects.equals(cmd.getPayType(), PayType.WECHAT))) {
            throw new BusinessException("支付方式不合法");
        }

        int updated = tradeOrderMapper.update(
                null,
                new LambdaUpdateWrapper<TradeOrder>()
                        .eq(TradeOrder::getId, order.getId())
                        .eq(TradeOrder::getBuyerId, buyerId)
                        .eq(TradeOrder::getStatus, OrderStatus.CREATED)
                        .eq(TradeOrder::getVersion, order.getVersion())
                        .set(TradeOrder::getStatus, OrderStatus.PAID)
                        .set(TradeOrder::getPayType, cmd.getPayType())
                        .set(TradeOrder::getPayTime, LocalDateTime.now())
                        .set(TradeOrder::getVersion, order.getVersion() + 1)
                        .set(TradeOrder::getUpdateTime, LocalDateTime.now())
        );

        if (updated == 0) {
            throw new BusinessException("支付失败，订单状态已变化");
        }
    }

    /**
     * 买家取消未支付订单
     *
     * 状态机：
     * CREATED -> CANCELED
     *
     * 库存处理：
     * 创建订单时已扣库存，所以取消时必须恢复库存。
     */
    @Override
    public void cancelOrder(Long buyerId, CancelOrderCmd cmd) {
        TradeOrder order = mustGetOrder(cmd.getOrderId());

        assertBuyer(buyerId, order);

        if (!Objects.equals(order.getStatus(), OrderStatus.CREATED)) {
            throw new BusinessException("只有待支付订单可以取消");
        }

        String reason = cmd.getCancelReason();
        if (reason == null || reason.isBlank()) {
            reason = "买家主动取消";
        }

        int updated = tradeOrderMapper.update(
                null,
                new LambdaUpdateWrapper<TradeOrder>()
                        .eq(TradeOrder::getId, order.getId())
                        .eq(TradeOrder::getBuyerId, buyerId)
                        .eq(TradeOrder::getStatus, OrderStatus.CREATED)
                        .eq(TradeOrder::getVersion, order.getVersion())
                        .set(TradeOrder::getStatus, OrderStatus.CANCELED)
                        .set(TradeOrder::getCancelReason, reason)
                        .set(TradeOrder::getCancelTime, LocalDateTime.now())
                        .set(TradeOrder::getVersion, order.getVersion() + 1)
                        .set(TradeOrder::getUpdateTime, LocalDateTime.now())
        );

        if (updated == 0) {
            throw new BusinessException("取消失败，订单状态已变化");
        }

        restoreStock(order.getListingId(), order.getId());
    }

    /**
     * 卖家发货
     *
     * 状态机：
     * PAID -> SHIPPED
     */
    @Override
    public void shipOrder(Long sellerId, ShipOrderCmd cmd) {
        TradeOrder order = mustGetOrder(cmd.getOrderId());

        assertSeller(sellerId, order);

        if (!Objects.equals(order.getStatus(), OrderStatus.PAID)) {
            throw new BusinessException("只有已支付订单可以发货");
        }

        if (cmd.getExpressCompany() == null || cmd.getExpressCompany().isBlank()) {
            throw new BusinessException("物流公司不能为空");
        }
        if (cmd.getExpressNo() == null || cmd.getExpressNo().isBlank()) {
            throw new BusinessException("物流单号不能为空");
        }

        int updated = tradeOrderMapper.update(
                null,
                new LambdaUpdateWrapper<TradeOrder>()
                        .eq(TradeOrder::getId, order.getId())
                        .eq(TradeOrder::getSellerId, sellerId)
                        .eq(TradeOrder::getStatus, OrderStatus.PAID)
                        .eq(TradeOrder::getVersion, order.getVersion())
                        .set(TradeOrder::getStatus, OrderStatus.SHIPPED)
                        .set(TradeOrder::getExpressCompany, cmd.getExpressCompany().trim())
                        .set(TradeOrder::getExpressNo, cmd.getExpressNo().trim())
                        .set(TradeOrder::getShipTime, LocalDateTime.now())
                        .set(TradeOrder::getVersion, order.getVersion() + 1)
                        .set(TradeOrder::getUpdateTime, LocalDateTime.now())
        );

        if (updated == 0) {
            throw new BusinessException("发货失败，订单状态已变化");
        }
    }

    /**
     * 买家确认收货
     *
     * 状态机：
     * SHIPPED -> FINISHED
     */
    @Override
    public void confirmReceive(Long buyerId, Long orderId) {
        TradeOrder order = mustGetOrder(orderId);

        assertBuyer(buyerId, order);

        if (!Objects.equals(order.getStatus(), OrderStatus.SHIPPED)) {
            throw new BusinessException("只有已发货订单可以确认收货");
        }

        if (!Objects.equals(order.getRefundStatus(), RefundStatus.NONE)
                && !Objects.equals(order.getRefundStatus(), RefundStatus.REJECTED)) {
            throw new BusinessException("退款处理中，不能确认收货");
        }

        int updated = tradeOrderMapper.update(
                null,
                new LambdaUpdateWrapper<TradeOrder>()
                        .eq(TradeOrder::getId, order.getId())
                        .eq(TradeOrder::getBuyerId, buyerId)
                        .eq(TradeOrder::getStatus, OrderStatus.SHIPPED)
                        .eq(TradeOrder::getVersion, order.getVersion())
                        .set(TradeOrder::getStatus, OrderStatus.FINISHED)
                        .set(TradeOrder::getReceiveTime, LocalDateTime.now())
                        .set(TradeOrder::getVersion, order.getVersion() + 1)
                        .set(TradeOrder::getUpdateTime, LocalDateTime.now())
        );

        if (updated == 0) {
            throw new BusinessException("确认收货失败，订单状态已变化");
        }
    }

    /**
     * 买家申请退款
     *
     * 状态机：
     * PAID / SHIPPED -> REFUNDING
     *
     * 说明：
     * 二手书交易中，已发货订单也允许申请退款，但需要管理员审核。
     */
    @Override
    public void applyRefund(Long buyerId, Long orderId, String refundReason) {
        TradeOrder order = mustGetOrder(orderId);

        assertBuyer(buyerId, order);

        if (!Objects.equals(order.getStatus(), OrderStatus.PAID)
                && !Objects.equals(order.getStatus(), OrderStatus.SHIPPED)) {
            throw new BusinessException("当前订单状态不允许申请退款");
        }

        if (!Objects.equals(order.getRefundStatus(), RefundStatus.NONE)
                && !Objects.equals(order.getRefundStatus(), RefundStatus.REJECTED)) {
            throw new BusinessException("订单已有退款申请处理中");
        }

        if (refundReason == null || refundReason.isBlank()) {
            throw new BusinessException("退款原因不能为空");
        }

        int updated = tradeOrderMapper.update(
                null,
                new LambdaUpdateWrapper<TradeOrder>()
                        .eq(TradeOrder::getId, order.getId())
                        .eq(TradeOrder::getBuyerId, buyerId)
                        .in(TradeOrder::getStatus, OrderStatus.PAID, OrderStatus.SHIPPED)
                        .eq(TradeOrder::getVersion, order.getVersion())
                        .set(TradeOrder::getRefundStatus, RefundStatus.APPLYING)
                        .set(TradeOrder::getRefundReason, refundReason.trim())
                        .set(TradeOrder::getVersion, order.getVersion() + 1)
                        .set(TradeOrder::getUpdateTime, LocalDateTime.now())
        );

        if (updated == 0) {
            throw new BusinessException("退款申请失败，订单状态已变化");
        }
    }

    /**
     * 管理员审核退款
     *
     * 通过：
     * PAID / SHIPPED -> REFUNDED，并恢复库存
     *
     * 拒绝：
     * refund_status APPLYING -> REJECTED，订单主状态不变
     */
    @Override
    public void reviewRefund(Long adminId, ReviewRefundCmd cmd) {
        User admin = mustGetUser(adminId);
        if (!Objects.equals(admin.getRole(), UserRole.ADMIN)) {
            throw new BusinessException("只有管理员可以审核退款");
        }

        TradeOrder order = mustGetOrder(cmd.getOrderId());

        if (!Objects.equals(order.getRefundStatus(), RefundStatus.APPLYING)) {
            throw new BusinessException("该订单没有待审核退款申请");
        }

        if (!Objects.equals(order.getStatus(), OrderStatus.PAID)
                && !Objects.equals(order.getStatus(), OrderStatus.SHIPPED)) {
            throw new BusinessException("当前订单状态不支持退款审核");
        }

        if (Boolean.TRUE.equals(cmd.getApproved())) {
            int updated = tradeOrderMapper.update(
                    null,
                    new LambdaUpdateWrapper<TradeOrder>()
                            .eq(TradeOrder::getId, order.getId())
                            .eq(TradeOrder::getRefundStatus, RefundStatus.APPLYING)
                            .eq(TradeOrder::getVersion, order.getVersion())
                            .set(TradeOrder::getStatus, OrderStatus.REFUNDED)
                            .set(TradeOrder::getRefundStatus, RefundStatus.APPROVED)
                            .set(TradeOrder::getRefundReviewReason, cmd.getReviewReason())
                            .set(TradeOrder::getRefundReviewUserId, adminId)
                            .set(TradeOrder::getRefundReviewTime, LocalDateTime.now())
                            .set(TradeOrder::getVersion, order.getVersion() + 1)
                            .set(TradeOrder::getUpdateTime, LocalDateTime.now())
            );

            if (updated == 0) {
                throw new BusinessException("退款审核失败，订单状态已变化");
            }

            restoreStock(order.getListingId(), order.getId());
        } else {
            if (cmd.getReviewReason() == null || cmd.getReviewReason().isBlank()) {
                throw new BusinessException("拒绝退款必须填写原因");
            }

            int updated = tradeOrderMapper.update(
                    null,
                    new LambdaUpdateWrapper<TradeOrder>()
                            .eq(TradeOrder::getId, order.getId())
                            .eq(TradeOrder::getRefundStatus, RefundStatus.APPLYING)
                            .eq(TradeOrder::getVersion, order.getVersion())
                            .set(TradeOrder::getRefundStatus, RefundStatus.REJECTED)
                            .set(TradeOrder::getRefundReviewReason, cmd.getReviewReason().trim())
                            .set(TradeOrder::getRefundReviewUserId, adminId)
                            .set(TradeOrder::getRefundReviewTime, LocalDateTime.now())
                            .set(TradeOrder::getVersion, order.getVersion() + 1)
                            .set(TradeOrder::getUpdateTime, LocalDateTime.now())
            );

            if (updated == 0) {
                throw new BusinessException("退款拒绝失败，订单状态已变化");
            }
        }
    }

    /**
     * 系统关闭超时未支付订单
     *
     * 可由定时任务调用：
     * 例如每分钟扫描 create_time < now - 30min 且 status = CREATED 的订单。
     */
    @Override
    public void closeTimeoutOrder(Long orderId) {
        TradeOrder order = mustGetOrder(orderId);

        if (!Objects.equals(order.getStatus(), OrderStatus.CREATED)) {
            return;
        }

        LocalDateTime expireTime = order.getCreateTime().plusMinutes(30);
        if (LocalDateTime.now().isBefore(expireTime)) {
            return;
        }

        int updated = tradeOrderMapper.update(
                null,
                new LambdaUpdateWrapper<TradeOrder>()
                        .eq(TradeOrder::getId, order.getId())
                        .eq(TradeOrder::getStatus, OrderStatus.CREATED)
                        .eq(TradeOrder::getVersion, order.getVersion())
                        .set(TradeOrder::getStatus, OrderStatus.CLOSED)
                        .set(TradeOrder::getCancelReason, "超时未支付，系统自动关闭")
                        .set(TradeOrder::getCancelTime, LocalDateTime.now())
                        .set(TradeOrder::getVersion, order.getVersion() + 1)
                        .set(TradeOrder::getUpdateTime, LocalDateTime.now())
        );

        if (updated > 0) {
            restoreStock(order.getListingId(), order.getId());
        }
    }

    /**
     * 恢复库存
     *
     * 注意：
     * 1. 订单创建时已扣减库存，取消或退款成功必须恢复
     * 2. 恢复库存不能超过 total_stock
     * 3. 如果商品原本 SOLD_OUT，恢复后自动变为 ON_SALE
     */
    private void restoreStock(Long listingId, Long orderId) {
        OrderItem item = orderItemMapper.selectOne(
                new LambdaQueryWrapper<OrderItem>()
                        .eq(OrderItem::getOrderId, orderId)
                        .eq(OrderItem::getListingId, listingId)
                        .last("limit 1")
        );

        if (item == null) {
            throw new BusinessException("订单明细不存在，无法恢复库存");
        }

        BookListing listing = bookListingMapper.selectById(listingId);
        if (listing == null) {
            throw new BusinessException("二手书不存在，无法恢复库存");
        }

        int quantity = item.getQuantity();

        int updated = bookListingMapper.update(
                null,
                new LambdaUpdateWrapper<BookListing>()
                        .eq(BookListing::getId, listingId)
                        .ge(BookListing::getSoldStock, quantity)
                        .le(BookListing::getAvailableStock, listing.getTotalStock() - quantity)
                        .setSql("available_stock = available_stock + " + quantity)
                        .setSql("sold_stock = sold_stock - " + quantity)
                        .set(BookListing::getUpdateTime, LocalDateTime.now())
        );

        if (updated == 0) {
            throw new BusinessException("恢复库存失败，请检查库存数据");
        }

        bookListingMapper.update(
                null,
                new LambdaUpdateWrapper<BookListing>()
                        .eq(BookListing::getId, listingId)
                        .eq(BookListing::getStatus, BookListingStatus.SOLD_OUT)
                        .gt(BookListing::getAvailableStock, 0)
                        .set(BookListing::getStatus, BookListingStatus.ON_SALE)
                        .set(BookListing::getUpdateTime, LocalDateTime.now())
        );
    }

    private TradeOrder mustGetOrder(Long orderId) {
        if (orderId == null) {
            throw new BusinessException("订单ID不能为空");
        }

        TradeOrder order = tradeOrderMapper.selectById(orderId);
        if (order == null) {
            throw new BusinessException("订单不存在");
        }

        return order;
    }

    private User mustGetUser(Long userId) {
        if (userId == null) {
            throw new BusinessException("用户ID不能为空");
        }

        User user = userMapper.selectById(userId);
        if (user == null) {
            throw new BusinessException("用户不存在");
        }

        if (Boolean.FALSE.equals(user.getEnabled())) {
            throw new BusinessException("用户已被禁用");
        }

        return user;
    }

    private void assertBuyer(Long buyerId, TradeOrder order) {
        if (!Objects.equals(order.getBuyerId(), buyerId)) {
            throw new BusinessException("只能操作自己的买家订单");
        }
    }

    private void assertSeller(Long sellerId, TradeOrder order) {
        if (!Objects.equals(order.getSellerId(), sellerId)) {
            throw new BusinessException("只能操作自己的卖家订单");
        }
    }

    private String generateOrderNo(Long orderId) {
        return "UB" + LocalDateTime.now()
                .toString()
                .replace("-", "")
                .replace(":", "")
                .replace(".", "")
                .replace("T", "")
                + orderId;
    }

    private String listingTitleSafe(String title) {
        if (title == null || title.isBlank()) {
            return "未命名二手书";
        }
        return title.trim();
    }
}
```
