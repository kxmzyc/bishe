## 1. `TakeoutOrderServiceImpl.java`

```java
package com.example.takeout.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.example.takeout.common.exception.BusinessException;
import com.example.takeout.common.security.CurrentUserContext;
import com.example.takeout.domain.dto.CreateOrderDTO;
import com.example.takeout.domain.dto.OrderItemDTO;
import com.example.takeout.domain.entity.*;
import com.example.takeout.domain.enums.*;
import com.example.takeout.mapper.*;
import com.example.takeout.service.TakeoutOrderService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.CollectionUtils;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.*;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * 外卖订单核心业务实现：
 * 1. 创建订单
 * 2. 菜品库存扣减
 * 3. 订单状态机流转
 * 4. 支付、取消、接单、配送、完成
 *
 * 并发控制策略：
 * - 库存扣减使用 SQL 条件更新：stock >= buyCount
 * - 订单状态变更使用 CAS 思路：where id = ? and status = ?
 * - 避免超卖、重复支付、重复取消、越权操作
 */
@Service
@RequiredArgsConstructor
@Transactional(rollbackFor = Exception.class)
public class TakeoutOrderServiceImpl extends ServiceImpl<OrderMapper, Order>
        implements TakeoutOrderService {

    private final OrderMapper orderMapper;
    private final OrderItemMapper orderItemMapper;
    private final DishMapper dishMapper;
    private final MerchantMapper merchantMapper;
    private final UserAddressMapper userAddressMapper;
    private final CartItemMapper cartItemMapper;

    /**
     * 用户创建外卖订单
     *
     * 核心校验：
     * 1. 用户只能为自己下单
     * 2. 商家必须正常营业
     * 3. 菜品必须属于同一商家
     * 4. 菜品必须已审核通过且上架
     * 5. 库存必须充足
     * 6. 扣减库存必须具备并发安全
     */
    @Override
    public Long createOrder(CreateOrderDTO dto) {
        Long userId = CurrentUserContext.getUserId();

        if (dto == null || CollectionUtils.isEmpty(dto.getItems())) {
            throw new BusinessException("订单商品不能为空");
        }
        if (dto.getAddressId() == null) {
            throw new BusinessException("请选择收货地址");
        }
        if (dto.getMerchantId() == null) {
            throw new BusinessException("商家ID不能为空");
        }

        UserAddress address = userAddressMapper.selectOne(
                new LambdaQueryWrapper<UserAddress>()
                        .eq(UserAddress::getId, dto.getAddressId())
                        .eq(UserAddress::getUserId, userId)
        );
        if (address == null) {
            throw new BusinessException("收货地址不存在或无权使用");
        }

        Merchant merchant = merchantMapper.selectById(dto.getMerchantId());
        if (merchant == null) {
            throw new BusinessException("商家不存在");
        }
        if (!MerchantStatus.OPEN.equals(merchant.getStatus())) {
            throw new BusinessException("商家当前未营业，无法下单");
        }

        List<OrderItemDTO> requestItems = mergeDuplicateDish(dto.getItems());
        Set<Long> dishIds = requestItems.stream()
                .map(OrderItemDTO::getDishId)
                .collect(Collectors.toSet());

        List<Dish> dishes = dishMapper.selectBatchIds(dishIds);
        if (dishes.size() != dishIds.size()) {
            throw new BusinessException("部分菜品不存在，请刷新后重试");
        }

        Map<Long, Dish> dishMap = dishes.stream()
                .collect(Collectors.toMap(Dish::getId, Function.identity()));

        BigDecimal totalAmount = BigDecimal.ZERO;
        List<OrderItem> orderItems = new ArrayList<>();

        for (OrderItemDTO itemDTO : requestItems) {
            if (itemDTO.getCount() == null || itemDTO.getCount() <= 0) {
                throw new BusinessException("菜品购买数量必须大于0");
            }

            Dish dish = dishMap.get(itemDTO.getDishId());

            if (!Objects.equals(dish.getMerchantId(), dto.getMerchantId())) {
                throw new BusinessException("订单中存在不属于当前商家的菜品");
            }
            if (!DishAuditStatus.APPROVED.equals(dish.getAuditStatus())) {
                throw new BusinessException("菜品【" + dish.getName() + "】尚未审核通过");
            }
            if (!DishSaleStatus.ON_SALE.equals(dish.getSaleStatus())) {
                throw new BusinessException("菜品【" + dish.getName() + "】已下架");
            }

            /*
             * 库存并发扣减：
             * update dish
             * set stock = stock - ?
             * where id = ? and stock >= ?
             *
             * 若 affectedRows = 0，说明库存不足或并发下已被其他订单扣完。
             */
            int affectedRows = dishMapper.update(
                    null,
                    new LambdaUpdateWrapper<Dish>()
                            .eq(Dish::getId, dish.getId())
                            .ge(Dish::getStock, itemDTO.getCount())
                            .setSql("stock = stock - " + itemDTO.getCount())
            );
            if (affectedRows == 0) {
                throw new BusinessException("菜品【" + dish.getName() + "】库存不足");
            }

            BigDecimal itemAmount = dish.getPrice()
                    .multiply(BigDecimal.valueOf(itemDTO.getCount()));
            totalAmount = totalAmount.add(itemAmount);

            OrderItem orderItem = new OrderItem();
            orderItem.setDishId(dish.getId());
            orderItem.setDishName(dish.getName());
            orderItem.setDishImage(dish.getImage());
            orderItem.setPrice(dish.getPrice());
            orderItem.setCount(itemDTO.getCount());
            orderItem.setAmount(itemAmount);
            orderItems.add(orderItem);
        }

        BigDecimal deliveryFee = merchant.getDeliveryFee() == null
                ? BigDecimal.ZERO
                : merchant.getDeliveryFee();

        BigDecimal packageFee = calculatePackageFee(requestItems);

        BigDecimal payableAmount = totalAmount
                .add(deliveryFee)
                .add(packageFee);

        Order order = new Order();
        order.setOrderNo(generateOrderNo());
        order.setUserId(userId);
        order.setMerchantId(dto.getMerchantId());
        order.setAddressId(address.getId());
        order.setReceiverName(address.getReceiverName());
        order.setReceiverPhone(address.getReceiverPhone());
        order.setReceiverAddress(address.getDetailAddress());
        order.setRemark(dto.getRemark());
        order.setTotalAmount(totalAmount);
        order.setDeliveryFee(deliveryFee);
        order.setPackageFee(packageFee);
        order.setPayableAmount(payableAmount);
        order.setPayStatus(PayStatus.UNPAID);
        order.setStatus(OrderStatus.WAIT_PAY);
        order.setCreateTime(LocalDateTime.now());
        order.setExpireTime(LocalDateTime.now().plusMinutes(30));

        orderMapper.insert(order);

        for (OrderItem item : orderItems) {
            item.setOrderId(order.getId());
            item.setCreateTime(LocalDateTime.now());
            orderItemMapper.insert(item);
        }

        /*
         * 如果前端从购物车下单，下单成功后清理对应购物车项。
         * 注意：必须限定 userId，防止删除其他用户购物车。
         */
        if (Boolean.TRUE.equals(dto.getClearCart())) {
            cartItemMapper.delete(
                    new LambdaQueryWrapper<CartItem>()
                            .eq(CartItem::getUserId, userId)
                            .eq(CartItem::getMerchantId, dto.getMerchantId())
                            .in(CartItem::getDishId, dishIds)
            );
        }

        return order.getId();
    }

    /**
     * 用户支付订单
     *
     * 状态机：
     * WAIT_PAY -> PAID_WAIT_ACCEPT
     *
     * 关键点：
     * 1. 只能支付自己的订单
     * 2. 只能支付待支付订单
     * 3. 订单过期不可支付，需要释放库存
     * 4. 状态变更使用 CAS，避免重复支付
     */
    @Override
    public void payOrder(Long orderId, String payChannel, String transactionNo) {
        Long userId = CurrentUserContext.getUserId();

        Order order = getOrderAndCheckOwner(orderId, userId);

        if (!OrderStatus.WAIT_PAY.equals(order.getStatus())) {
            throw new BusinessException("当前订单状态不允许支付");
        }
        if (!PayStatus.UNPAID.equals(order.getPayStatus())) {
            throw new BusinessException("订单已支付，请勿重复操作");
        }

        if (order.getExpireTime() != null && LocalDateTime.now().isAfter(order.getExpireTime())) {
            cancelExpiredOrderAndReturnStock(order);
            throw new BusinessException("订单已超时关闭，请重新下单");
        }

        int affectedRows = orderMapper.update(
                null,
                new LambdaUpdateWrapper<Order>()
                        .eq(Order::getId, orderId)
                        .eq(Order::getUserId, userId)
                        .eq(Order::getStatus, OrderStatus.WAIT_PAY)
                        .eq(Order::getPayStatus, PayStatus.UNPAID)
                        .set(Order::getStatus, OrderStatus.PAID_WAIT_ACCEPT)
                        .set(Order::getPayStatus, PayStatus.PAID)
                        .set(Order::getPayChannel, payChannel)
                        .set(Order::getTransactionNo, transactionNo)
                        .set(Order::getPayTime, LocalDateTime.now())
                        .set(Order::getUpdateTime, LocalDateTime.now())
        );

        if (affectedRows == 0) {
            throw new BusinessException("订单支付状态已变化，请勿重复支付");
        }
    }

    /**
     * 用户取消订单
     *
     * 允许取消：
     * WAIT_PAY
     * PAID_WAIT_ACCEPT
     *
     * 不允许取消：
     * ACCEPTED、DELIVERING、COMPLETED
     */
    @Override
    public void cancelOrder(Long orderId, String reason) {
        Long userId = CurrentUserContext.getUserId();

        Order order = getOrderAndCheckOwner(orderId, userId);

        if (!OrderStatus.WAIT_PAY.equals(order.getStatus())
                && !OrderStatus.PAID_WAIT_ACCEPT.equals(order.getStatus())) {
            throw new BusinessException("当前订单状态不允许取消");
        }

        OrderStatus oldStatus = order.getStatus();

        int affectedRows = orderMapper.update(
                null,
                new LambdaUpdateWrapper<Order>()
                        .eq(Order::getId, orderId)
                        .eq(Order::getUserId, userId)
                        .eq(Order::getStatus, oldStatus)
                        .set(Order::getStatus, OrderStatus.CANCELED)
                        .set(Order::getCancelReason, reason)
                        .set(Order::getCancelTime, LocalDateTime.now())
                        .set(Order::getUpdateTime, LocalDateTime.now())
        );

        if (affectedRows == 0) {
            throw new BusinessException("订单状态已变化，取消失败");
        }

        returnStock(orderId);

        /*
         * 已支付订单取消时，真实项目应调用第三方支付退款接口。
         * 这里仅将退款状态落库，便于毕业设计答辩展示闭环。
         */
        if (PayStatus.PAID.equals(order.getPayStatus())) {
            orderMapper.update(
                    null,
                    new LambdaUpdateWrapper<Order>()
                            .eq(Order::getId, orderId)
                            .set(Order::getRefundStatus, RefundStatus.WAIT_REFUND)
                            .set(Order::getUpdateTime, LocalDateTime.now())
            );
        }
    }

    /**
     * 商家接单
     *
     * 状态机：
     * PAID_WAIT_ACCEPT -> ACCEPTED
     *
     * 权限边界：
     * 当前登录商家只能操作自己的订单。
     */
    @Override
    public void merchantAcceptOrder(Long orderId) {
        Long merchantId = CurrentUserContext.getMerchantId();

        Order order = orderMapper.selectById(orderId);
        if (order == null) {
            throw new BusinessException("订单不存在");
        }
        if (!Objects.equals(order.getMerchantId(), merchantId)) {
            throw new BusinessException("无权操作其他商家的订单");
        }
        if (!OrderStatus.PAID_WAIT_ACCEPT.equals(order.getStatus())) {
            throw new BusinessException("只有已支付待接单订单可以接单");
        }

        int affectedRows = orderMapper.update(
                null,
                new LambdaUpdateWrapper<Order>()
                        .eq(Order::getId, orderId)
                        .eq(Order::getMerchantId, merchantId)
                        .eq(Order::getStatus, OrderStatus.PAID_WAIT_ACCEPT)
                        .set(Order::getStatus, OrderStatus.ACCEPTED)
                        .set(Order::getAcceptTime, LocalDateTime.now())
                        .set(Order::getUpdateTime, LocalDateTime.now())
        );

        if (affectedRows == 0) {
            throw new BusinessException("订单状态已变化，接单失败");
        }
    }

    /**
     * 商家拒单
     *
     * 状态机：
     * PAID_WAIT_ACCEPT -> REJECTED
     *
     * 拒单后：
     * 1. 退回库存
     * 2. 已支付订单进入待退款状态
     */
    @Override
    public void merchantRejectOrder(Long orderId, String reason) {
        Long merchantId = CurrentUserContext.getMerchantId();

        Order order = orderMapper.selectById(orderId);
        if (order == null) {
            throw new BusinessException("订单不存在");
        }
        if (!Objects.equals(order.getMerchantId(), merchantId)) {
            throw new BusinessException("无权操作其他商家的订单");
        }
        if (!OrderStatus.PAID_WAIT_ACCEPT.equals(order.getStatus())) {
            throw new BusinessException("当前订单状态不允许拒单");
        }

        int affectedRows = orderMapper.update(
                null,
                new LambdaUpdateWrapper<Order>()
                        .eq(Order::getId, orderId)
                        .eq(Order::getMerchantId, merchantId)
                        .eq(Order::getStatus, OrderStatus.PAID_WAIT_ACCEPT)
                        .set(Order::getStatus, OrderStatus.REJECTED)
                        .set(Order::getRejectReason, reason)
                        .set(Order::getRejectTime, LocalDateTime.now())
                        .set(Order::getRefundStatus, RefundStatus.WAIT_REFUND)
                        .set(Order::getUpdateTime, LocalDateTime.now())
        );

        if (affectedRows == 0) {
            throw new BusinessException("订单状态已变化，拒单失败");
        }

        returnStock(orderId);
    }

    /**
     * 商家发起配送
     *
     * 状态机：
     * ACCEPTED -> DELIVERING
     */
    @Override
    public void startDelivery(Long orderId, String riderName, String riderPhone) {
        Long merchantId = CurrentUserContext.getMerchantId();

        if (riderName == null || riderName.isBlank()) {
            throw new BusinessException("骑手姓名不能为空");
        }
        if (riderPhone == null || riderPhone.isBlank()) {
            throw new BusinessException("骑手手机号不能为空");
        }

        int affectedRows = orderMapper.update(
                null,
                new LambdaUpdateWrapper<Order>()
                        .eq(Order::getId, orderId)
                        .eq(Order::getMerchantId, merchantId)
                        .eq(Order::getStatus, OrderStatus.ACCEPTED)
                        .set(Order::getStatus, OrderStatus.DELIVERING)
                        .set(Order::getRiderName, riderName)
                        .set(Order::getRiderPhone, riderPhone)
                        .set(Order::getDeliveryTime, LocalDateTime.now())
                        .set(Order::getUpdateTime, LocalDateTime.now())
        );

        if (affectedRows == 0) {
            throw new BusinessException("只有已接单订单可以开始配送，或您无权操作该订单");
        }
    }

    /**
     * 用户确认收货
     *
     * 状态机：
     * DELIVERING -> COMPLETED
     */
    @Override
    public void confirmReceive(Long orderId) {
        Long userId = CurrentUserContext.getUserId();

        int affectedRows = orderMapper.update(
                null,
                new LambdaUpdateWrapper<Order>()
                        .eq(Order::getId, orderId)
                        .eq(Order::getUserId, userId)
                        .eq(Order::getStatus, OrderStatus.DELIVERING)
                        .set(Order::getStatus, OrderStatus.COMPLETED)
                        .set(Order::getCompleteTime, LocalDateTime.now())
                        .set(Order::getUpdateTime, LocalDateTime.now())
        );

        if (affectedRows == 0) {
            throw new BusinessException("只有配送中的本人订单可以确认收货");
        }
    }

    /**
     * 系统自动关闭超时未支付订单
     *
     * 通常由定时任务调用。
     */
    @Override
    public void closeTimeoutUnpaidOrders(int limit) {
        List<Order> timeoutOrders = orderMapper.selectList(
                new LambdaQueryWrapper<Order>()
                        .eq(Order::getStatus, OrderStatus.WAIT_PAY)
                        .eq(Order::getPayStatus, PayStatus.UNPAID)
                        .lt(Order::getExpireTime, LocalDateTime.now())
                        .last("limit " + Math.max(limit, 1))
        );

        for (Order order : timeoutOrders) {
            cancelExpiredOrderAndReturnStock(order);
        }
    }

    private Order getOrderAndCheckOwner(Long orderId, Long userId) {
        if (orderId == null) {
            throw new BusinessException("订单ID不能为空");
        }

        Order order = orderMapper.selectById(orderId);
        if (order == null) {
            throw new BusinessException("订单不存在");
        }
        if (!Objects.equals(order.getUserId(), userId)) {
            throw new BusinessException("无权操作他人订单");
        }
        return order;
    }

    private void cancelExpiredOrderAndReturnStock(Order order) {
        int affectedRows = orderMapper.update(
                null,
                new LambdaUpdateWrapper<Order>()
                        .eq(Order::getId, order.getId())
                        .eq(Order::getStatus, OrderStatus.WAIT_PAY)
                        .eq(Order::getPayStatus, PayStatus.UNPAID)
                        .set(Order::getStatus, OrderStatus.CLOSED)
                        .set(Order::getCancelReason, "订单超时未支付，系统自动关闭")
                        .set(Order::getCancelTime, LocalDateTime.now())
                        .set(Order::getUpdateTime, LocalDateTime.now())
        );

        if (affectedRows > 0) {
            returnStock(order.getId());
        }
    }

    private void returnStock(Long orderId) {
        List<OrderItem> items = orderItemMapper.selectList(
                new LambdaQueryWrapper<OrderItem>()
                        .eq(OrderItem::getOrderId, orderId)
        );

        for (OrderItem item : items) {
            dishMapper.update(
                    null,
                    new LambdaUpdateWrapper<Dish>()
                            .eq(Dish::getId, item.getDishId())
                            .setSql("stock = stock + " + item.getCount())
            );
        }
    }

    private List<OrderItemDTO> mergeDuplicateDish(List<OrderItemDTO> items) {
        Map<Long, Integer> countMap = new LinkedHashMap<>();

        for (OrderItemDTO item : items) {
            if (item.getDishId() == null) {
                throw new BusinessException("菜品ID不能为空");
            }
            if (item.getCount() == null || item.getCount() <= 0) {
                throw new BusinessException("购买数量必须大于0");
            }
            countMap.merge(item.getDishId(), item.getCount(), Integer::sum);
        }

        return countMap.entrySet()
                .stream()
                .map(entry -> {
                    OrderItemDTO dto = new OrderItemDTO();
                    dto.setDishId(entry.getKey());
                    dto.setCount(entry.getValue());
                    return dto;
                })
                .collect(Collectors.toList());
    }

    private BigDecimal calculatePackageFee(List<OrderItemDTO> items) {
        /*
         * 简化处理：
         * 每份菜品打包费 0.5 元。
         * 真实项目可从 Dish.packageFee 字段读取。
         */
        int totalCount = items.stream()
                .mapToInt(OrderItemDTO::getCount)
                .sum();

        return BigDecimal.valueOf(totalCount)
                .multiply(new BigDecimal("0.50"));
    }

    private String generateOrderNo() {
        return "OD"
                + LocalDateTime.now()
                .format(java.time.format.DateTimeFormatter.ofPattern("yyyyMMddHHmmssSSS"))
                + String.format("%06d", new Random().nextInt(1_000_000));
    }
}
```

---

## 2. `DishManageServiceImpl.java`

```java
package com.example.takeout.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.example.takeout.common.exception.BusinessException;
import com.example.takeout.common.security.CurrentUserContext;
import com.example.takeout.domain.dto.BatchStockDTO;
import com.example.takeout.domain.dto.DishCreateDTO;
import com.example.takeout.domain.dto.DishUpdateDTO;
import com.example.takeout.domain.entity.Dish;
import com.example.takeout.domain.entity.Merchant;
import com.example.takeout.domain.enums.DishAuditStatus;
import com.example.takeout.domain.enums.DishSaleStatus;
import com.example.takeout.domain.enums.MerchantStatus;
import com.example.takeout.domain.enums.UserRole;
import com.example.takeout.mapper.DishMapper;
import com.example.takeout.mapper.MerchantMapper;
import com.example.takeout.service.DishManageService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Objects;

/**
 * 菜品管理核心业务实现：
 * 1. 商家新增、修改菜品
 * 2. 菜品提交平台审核
 * 3. 平台审核通过 / 驳回
 * 4. 菜品上下架
 * 5. 批量库存调整
 *
 * 业务复杂度体现：
 * - 商家权限边界
 * - 平台审核流
 * - 审核状态机
 * - 上架前置条件校验
 * - 库存并发安全调整
 */
@Service
@RequiredArgsConstructor
@Transactional(rollbackFor = Exception.class)
public class DishManageServiceImpl extends ServiceImpl<DishMapper, Dish>
        implements DishManageService {

    private final DishMapper dishMapper;
    private final MerchantMapper merchantMapper;

    /**
     * 商家新增菜品
     *
     * 初始状态：
     * auditStatus = DRAFT
     * saleStatus = OFF_SALE
     *
     * 说明：
     * 菜品必须先提交审核，平台审核通过后才能上架销售。
     */
    @Override
    public Long createDish(DishCreateDTO dto) {
        Long merchantId = CurrentUserContext.getMerchantId();

        checkMerchantCanManageDish(merchantId);
        validateDishBaseInfo(dto.getName(), dto.getPrice(), dto.getStock());

        Dish dish = new Dish();
        dish.setMerchantId(merchantId);
        dish.setCategoryId(dto.getCategoryId());
        dish.setName(dto.getName());
        dish.setDescription(dto.getDescription());
        dish.setImage(dto.getImage());
        dish.setPrice(dto.getPrice());
        dish.setStock(dto.getStock());
        dish.setAuditStatus(DishAuditStatus.DRAFT);
        dish.setSaleStatus(DishSaleStatus.OFF_SALE);
        dish.setCreateTime(LocalDateTime.now());
        dish.setUpdateTime(LocalDateTime.now());

        dishMapper.insert(dish);

        return dish.getId();
    }

    /**
     * 商家修改菜品
     *
     * 状态约束：
     * 1. 已上架菜品不允许直接改核心信息，避免用户看到价格与库存不一致
     * 2. 已审核通过的菜品修改后需要重新审核
     * 3. 审核中的菜品不允许修改，避免审核内容漂移
     */
    @Override
    public void updateDish(DishUpdateDTO dto) {
        Long merchantId = CurrentUserContext.getMerchantId();

        if (dto == null || dto.getId() == null) {
            throw new BusinessException("菜品ID不能为空");
        }

        Dish dish = getDishAndCheckMerchant(dto.getId(), merchantId);

        if (DishAuditStatus.PENDING.equals(dish.getAuditStatus())) {
            throw new BusinessException("菜品正在审核中，不允许修改");
        }
        if (DishSaleStatus.ON_SALE.equals(dish.getSaleStatus())) {
            throw new BusinessException("已上架菜品请先下架后再修改");
        }

        validateDishBaseInfo(dto.getName(), dto.getPrice(), dto.getStock());

        Dish update = new Dish();
        update.setId(dto.getId());
        update.setCategoryId(dto.getCategoryId());
        update.setName(dto.getName());
        update.setDescription(dto.getDescription());
        update.setImage(dto.getImage());
        update.setPrice(dto.getPrice());
        update.setStock(dto.getStock());

        /*
         * 已通过或已驳回的菜品，只要修改核心信息，都需要重新进入草稿状态再提交审核。
         */
        update.setAuditStatus(DishAuditStatus.DRAFT);
        update.setSaleStatus(DishSaleStatus.OFF_SALE);
        update.setAuditRemark(null);
        update.setAuditUserId(null);
        update.setAuditTime(null);
        update.setUpdateTime(LocalDateTime.now());

        int affectedRows = dishMapper.update(
                update,
                new LambdaUpdateWrapper<Dish>()
                        .eq(Dish::getId, dto.getId())
                        .eq(Dish::getMerchantId, merchantId)
                        .ne(Dish::getAuditStatus, DishAuditStatus.PENDING)
                        .eq(Dish::getSaleStatus, DishSaleStatus.OFF_SALE)
        );

        if (affectedRows == 0) {
            throw new BusinessException("菜品状态已变化，修改失败");
        }
    }

    /**
     * 商家提交菜品审核
     *
     * 状态机：
     * DRAFT / REJECTED -> PENDING
     *
     * 前置校验：
     * 1. 菜品信息完整
     * 2. 库存不能为负
     * 3. 商家必须处于正常状态
     */
    @Override
    public void submitAudit(Long dishId) {
        Long merchantId = CurrentUserContext.getMerchantId();

        Dish dish = getDishAndCheckMerchant(dishId, merchantId);

        if (!DishAuditStatus.DRAFT.equals(dish.getAuditStatus())
                && !DishAuditStatus.REJECTED.equals(dish.getAuditStatus())) {
            throw new BusinessException("只有草稿或审核驳回的菜品可以提交审核");
        }

        validateDishCanSubmit(dish);

        int affectedRows = dishMapper.update(
                null,
                new LambdaUpdateWrapper<Dish>()
                        .eq(Dish::getId, dishId)
                        .eq(Dish::getMerchantId, merchantId)
                        .in(Dish::getAuditStatus, DishAuditStatus.DRAFT, DishAuditStatus.REJECTED)
                        .set(Dish::getAuditStatus, DishAuditStatus.PENDING)
                        .set(Dish::getSaleStatus, DishSaleStatus.OFF_SALE)
                        .set(Dish::getSubmitTime, LocalDateTime.now())
                        .set(Dish::getAuditRemark, null)
                        .set(Dish::getUpdateTime, LocalDateTime.now())
        );

        if (affectedRows == 0) {
            throw new BusinessException("菜品审核状态已变化，提交失败");
        }
    }

    /**
     * 平台管理员审核通过菜品
     *
     * 状态机：
     * PENDING -> APPROVED
     *
     * 权限边界：
     * 只有平台管理员可以审核。
     */
    @Override
    public void approveDish(Long dishId, String remark) {
        checkPlatformAdmin();

        if (dishId == null) {
            throw new BusinessException("菜品ID不能为空");
        }

        Dish dish = dishMapper.selectById(dishId);
        if (dish == null) {
            throw new BusinessException("菜品不存在");
        }
        if (!DishAuditStatus.PENDING.equals(dish.getAuditStatus())) {
            throw new BusinessException("只有待审核菜品可以审核通过");
        }

        validateDishCanSubmit(dish);

        int affectedRows = dishMapper.update(
                null,
                new LambdaUpdateWrapper<Dish>()
                        .eq(Dish::getId, dishId)
                        .eq(Dish::getAuditStatus, DishAuditStatus.PENDING)
                        .set(Dish::getAuditStatus, DishAuditStatus.APPROVED)
                        .set(Dish::getAuditRemark, remark)
                        .set(Dish::getAuditUserId, CurrentUserContext.getUserId())
                        .set(Dish::getAuditTime, LocalDateTime.now())
                        .set(Dish::getUpdateTime, LocalDateTime.now())
        );

        if (affectedRows == 0) {
            throw new BusinessException("菜品状态已变化，审核失败");
        }
    }

    /**
     * 平台管理员驳回菜品
     *
     * 状态机：
     * PENDING -> REJECTED
     */
    @Override
    public void rejectDish(Long dishId, String rejectReason) {
        checkPlatformAdmin();

        if (dishId == null) {
            throw new BusinessException("菜品ID不能为空");
        }
        if (rejectReason == null || rejectReason.isBlank()) {
            throw new BusinessException("驳回原因不能为空");
        }

        int affectedRows = dishMapper.update(
                null,
                new LambdaUpdateWrapper<Dish>()
                        .eq(Dish::getId, dishId)
                        .eq(Dish::getAuditStatus, DishAuditStatus.PENDING)
                        .set(Dish::getAuditStatus, DishAuditStatus.REJECTED)
                        .set(Dish::getSaleStatus, DishSaleStatus.OFF_SALE)
                        .set(Dish::getAuditRemark, rejectReason)
                        .set(Dish::getAuditUserId, CurrentUserContext.getUserId())
                        .set(Dish::getAuditTime, LocalDateTime.now())
                        .set(Dish::getUpdateTime, LocalDateTime.now())
        );

        if (affectedRows == 0) {
            throw new BusinessException("只有待审核菜品可以驳回");
        }
    }

    /**
     * 商家上架菜品
     *
     * 状态约束：
     * 1. 必须审核通过
     * 2. 库存必须大于0
     * 3. 商家必须营业
     */
    @Override
    public void onSale(Long dishId) {
        Long merchantId = CurrentUserContext.getMerchantId();

        Dish dish = getDishAndCheckMerchant(dishId, merchantId);

        if (!DishAuditStatus.APPROVED.equals(dish.getAuditStatus())) {
            throw new BusinessException("菜品未审核通过，不能上架");
        }
        if (dish.getStock() == null || dish.getStock() <= 0) {
            throw new BusinessException("菜品库存不足，不能上架");
        }

        Merchant merchant = merchantMapper.selectById(merchantId);
        if (merchant == null || !MerchantStatus.OPEN.equals(merchant.getStatus())) {
            throw new BusinessException("商家未营业，不能上架菜品");
        }

        int affectedRows = dishMapper.update(
                null,
                new LambdaUpdateWrapper<Dish>()
                        .eq(Dish::getId, dishId)
                        .eq(Dish::getMerchantId, merchantId)
                        .eq(Dish::getAuditStatus, DishAuditStatus.APPROVED)
                        .gt(Dish::getStock, 0)
                        .set(Dish::getSaleStatus, DishSaleStatus.ON_SALE)
                        .set(Dish::getUpdateTime, LocalDateTime.now())
        );

        if (affectedRows == 0) {
            throw new BusinessException("菜品状态已变化，上架失败");
        }
    }

    /**
     * 商家下架菜品
     *
     * 状态约束：
     * 任意审核状态均可下架，但只能操作自己的菜品。
     */
    @Override
    public void offSale(Long dishId) {
        Long merchantId = CurrentUserContext.getMerchantId();

        int affectedRows = dishMapper.update(
                null,
                new LambdaUpdateWrapper<Dish>()
                        .eq(Dish::getId, dishId)
                        .eq(Dish::getMerchantId, merchantId)
                        .set(Dish::getSaleStatus, DishSaleStatus.OFF_SALE)
                        .set(Dish::getUpdateTime, LocalDateTime.now())
        );

        if (affectedRows == 0) {
            throw new BusinessException("菜品不存在或无权下架");
        }
    }

    /**
     * 商家批量调整库存
     *
     * 并发控制：
     * - 增加库存：直接 stock = stock + delta
     * - 减少库存：必须满足 stock + delta >= 0
     *
     * 例如：
     * 当前库存 5，delta = -3，可成功。
     * 当前库存 5，delta = -8，失败，避免库存为负。
     */
    @Override
    public void batchAdjustStock(List<BatchStockDTO> stockList) {
        Long merchantId = CurrentUserContext.getMerchantId();

        if (stockList == null || stockList.isEmpty()) {
            throw new BusinessException("库存调整列表不能为空");
        }

        for (BatchStockDTO dto : stockList) {
            if (dto.getDishId() == null) {
                throw new BusinessException("菜品ID不能为空");
            }
            if (dto.getDelta() == null || dto.getDelta() == 0) {
                throw new BusinessException("库存调整数量不能为0");
            }

            LambdaUpdateWrapper<Dish> wrapper = new LambdaUpdateWrapper<Dish>()
                    .eq(Dish::getId, dto.getDishId())
                    .eq(Dish::getMerchantId, merchantId)
                    .setSql("stock = stock + " + dto.getDelta())
                    .set(Dish::getUpdateTime, LocalDateTime.now());

            /*
             * 减库存时增加条件：
             * stock >= abs(delta)
             * 保证并发场景下库存不会被扣成负数。
             */
            if (dto.getDelta() < 0) {
                wrapper.ge(Dish::getStock, Math.abs(dto.getDelta()));
            }

            int affectedRows = dishMapper.update(null, wrapper);
            if (affectedRows == 0) {
                throw new BusinessException("菜品ID=" + dto.getDishId() + " 库存不足或无权调整");
            }
        }
    }

    /**
     * 商家删除菜品
     *
     * 删除约束：
     * 1. 已上架菜品不能删除
     * 2. 待审核菜品不能删除
     * 3. 只能删除自己的菜品
     *
     * 这里采用逻辑删除由 MyBatis-Plus @TableLogic 完成。
     */
    @Override
    public void deleteDish(Long dishId) {
        Long merchantId = CurrentUserContext.getMerchantId();

        Dish dish = getDishAndCheckMerchant(dishId, merchantId);

        if (DishSaleStatus.ON_SALE.equals(dish.getSaleStatus())) {
            throw new BusinessException("已上架菜品不能删除");
        }
        if (DishAuditStatus.PENDING.equals(dish.getAuditStatus())) {
            throw new BusinessException("审核中的菜品不能删除");
        }

        int affectedRows = dishMapper.delete(
                new LambdaQueryWrapper<Dish>()
                        .eq(Dish::getId, dishId)
                        .eq(Dish::getMerchantId, merchantId)
                        .ne(Dish::getSaleStatus, DishSaleStatus.ON_SALE)
                        .ne(Dish::getAuditStatus, DishAuditStatus.PENDING)
        );

        if (affectedRows == 0) {
            throw new BusinessException("菜品状态已变化，删除失败");
        }
    }

    private Dish getDishAndCheckMerchant(Long dishId, Long merchantId) {
        if (dishId == null) {
            throw new BusinessException("菜品ID不能为空");
        }

        Dish dish = dishMapper.selectById(dishId);
        if (dish == null) {
            throw new BusinessException("菜品不存在");
        }
        if (!Objects.equals(dish.getMerchantId(), merchantId)) {
            throw new BusinessException("无权操作其他商家的菜品");
        }

        return dish;
    }

    private void checkMerchantCanManageDish(Long merchantId) {
        if (merchantId == null) {
            throw new BusinessException("当前账号未绑定商家，无法管理菜品");
        }

        Merchant merchant = merchantMapper.selectById(merchantId);
        if (merchant == null) {
            throw new BusinessException("商家不存在");
        }

        if (MerchantStatus.DISABLED.equals(merchant.getStatus())) {
            throw new BusinessException("商家已被平台禁用，无法管理菜品");
        }
    }

    private void checkPlatformAdmin() {
        UserRole role = CurrentUserContext.getRole();
        if (!UserRole.PLATFORM_ADMIN.equals(role)) {
            throw new BusinessException("只有平台管理员可以审核菜品");
        }
    }

    private void validateDishBaseInfo(String name, BigDecimal price, Integer stock) {
        if (name == null || name.isBlank()) {
            throw new BusinessException("菜品名称不能为空");
        }
        if (name.length() > 50) {
            throw new BusinessException("菜品名称不能超过50个字符");
        }
        if (price == null || price.compareTo(BigDecimal.ZERO) <= 0) {
            throw new BusinessException("菜品价格必须大于0");
        }
        if (price.compareTo(new BigDecimal("9999.99")) > 0) {
            throw new BusinessException("菜品价格不能超过9999.99元");
        }
        if (stock == null || stock < 0) {
            throw new BusinessException("菜品库存不能小于0");
        }
    }

    private void validateDishCanSubmit(Dish dish) {
        validateDishBaseInfo(dish.getName(), dish.getPrice(), dish.getStock());

        if (dish.getCategoryId() == null) {
            throw new BusinessException("菜品分类不能为空");
        }
        if (dish.getImage() == null || dish.getImage().isBlank()) {
            throw new BusinessException("菜品图片不能为空");
        }
        if (dish.getDescription() == null || dish.getDescription().isBlank()) {
            throw new BusinessException("菜品描述不能为空");
        }

        Merchant merchant = merchantMapper.selectById(dish.getMerchantId());
        if (merchant == null) {
            throw new BusinessException("所属商家不存在");
        }
        if (MerchantStatus.DISABLED.equals(merchant.getStatus())) {
            throw new BusinessException("所属商家已被禁用，不能提交审核");
        }
    }
}
```
