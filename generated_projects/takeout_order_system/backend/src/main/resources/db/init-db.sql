SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

CREATE DATABASE IF NOT EXISTS takeaway_ordering_system
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_general_ci;

USE takeaway_ordering_system;

DROP TABLE IF EXISTS dish_review;
DROP TABLE IF EXISTS delivery_record;
DROP TABLE IF EXISTS payment_record;
DROP TABLE IF EXISTS order_item;
DROP TABLE IF EXISTS order_info;
DROP TABLE IF EXISTS shopping_cart;
DROP TABLE IF EXISTS dish;
DROP TABLE IF EXISTS dish_category;
DROP TABLE IF EXISTS shop;
DROP TABLE IF EXISTS user_address;
DROP TABLE IF EXISTS sys_user;

SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE sys_user (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '用户主键ID，系统内所有用户的唯一标识',
    username VARCHAR(50) NOT NULL COMMENT '登录用户名，要求全局唯一，用于后台或前台登录',
    password_hash VARCHAR(255) NOT NULL COMMENT '用户密码加密后的哈希值，禁止存储明文密码',
    real_name VARCHAR(50) DEFAULT NULL COMMENT '用户真实姓名或管理员姓名，用于订单联系人或后台展示',
    nickname VARCHAR(50) DEFAULT NULL COMMENT '用户昵称，用于前端个人中心展示',
    phone VARCHAR(20) NOT NULL COMMENT '手机号，要求全局唯一，用于登录、下单联系和配送联系',
    email VARCHAR(100) DEFAULT NULL COMMENT '电子邮箱，用于找回密码或接收系统通知',
    avatar_url VARCHAR(255) DEFAULT NULL COMMENT '头像图片访问地址，存储相对路径或完整URL',
    gender TINYINT NOT NULL DEFAULT 0 COMMENT '性别：0未知，1男，2女',
    user_role TINYINT NOT NULL DEFAULT 1 COMMENT '用户角色：1普通顾客，2商家管理员，3配送员，9系统管理员',
    user_status TINYINT NOT NULL DEFAULT 1 COMMENT '账号状态：0禁用，1正常',
    last_login_time DATETIME(3) DEFAULT NULL COMMENT '最近一次登录时间，用于安全审计和用户活跃度统计',
    create_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间，记录数据首次写入时间',
    update_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间，记录数据最后一次修改时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_sys_user_username (username),
    UNIQUE KEY uk_sys_user_phone (phone),
    KEY idx_sys_user_role_status (user_role, user_status),
    KEY idx_sys_user_create_time (create_time),
    CONSTRAINT chk_sys_user_gender CHECK (gender IN (0, 1, 2)),
    CONSTRAINT chk_sys_user_role CHECK (user_role IN (1, 2, 3, 9)),
    CONSTRAINT chk_sys_user_status CHECK (user_status IN (0, 1)),
    CONSTRAINT chk_sys_user_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='系统用户表，统一存储顾客、商家管理员、配送员和系统管理员账号信息';

CREATE TABLE user_address (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '收货地址主键ID，用户地址的唯一标识',
    user_id BIGINT UNSIGNED NOT NULL COMMENT '所属用户ID，关联sys_user.id，表示该地址属于哪个顾客',
    receiver_name VARCHAR(50) NOT NULL COMMENT '收货人姓名，下单时用于配送联系',
    receiver_phone VARCHAR(20) NOT NULL COMMENT '收货人手机号，下单时用于骑手联系',
    province VARCHAR(50) NOT NULL COMMENT '省份名称，例如广东省',
    city VARCHAR(50) NOT NULL COMMENT '城市名称，例如广州市',
    district VARCHAR(50) NOT NULL COMMENT '区县名称，例如天河区',
    detail_address VARCHAR(255) NOT NULL COMMENT '详细地址，例如街道、门牌号、宿舍楼和房间号',
    longitude DECIMAL(10, 6) DEFAULT NULL COMMENT '地址经度，用于距离计算和地图定位',
    latitude DECIMAL(10, 6) DEFAULT NULL COMMENT '地址纬度，用于距离计算和地图定位',
    is_default TINYINT NOT NULL DEFAULT 0 COMMENT '是否默认地址：0否，1是，同一用户通常只有一个默认地址',
    address_tag VARCHAR(20) DEFAULT NULL COMMENT '地址标签，例如家、公司、学校，便于用户识别',
    create_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间，记录数据首次写入时间',
    update_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间，记录数据最后一次修改时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    KEY idx_user_address_user_id (user_id),
    KEY idx_user_address_default (user_id, is_default, is_deleted),
    CONSTRAINT fk_user_address_user_id FOREIGN KEY (user_id) REFERENCES sys_user (id),
    CONSTRAINT chk_user_address_default CHECK (is_default IN (0, 1)),
    CONSTRAINT chk_user_address_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='用户收货地址表，存储顾客下单时可选择的配送地址';

CREATE TABLE shop (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '店铺主键ID，外卖商家的唯一标识',
    owner_user_id BIGINT UNSIGNED NOT NULL COMMENT '店铺负责人用户ID，关联sys_user.id，角色通常为商家管理员',
    shop_name VARCHAR(100) NOT NULL COMMENT '店铺名称，用于前端列表、搜索和订单展示',
    shop_logo VARCHAR(255) DEFAULT NULL COMMENT '店铺Logo图片地址，用于首页和店铺详情展示',
    shop_notice VARCHAR(500) DEFAULT NULL COMMENT '店铺公告，例如营业说明、优惠信息或临时通知',
    contact_phone VARCHAR(20) NOT NULL COMMENT '店铺联系电话，用于用户咨询和平台联系商家',
    province VARCHAR(50) NOT NULL COMMENT '店铺所在省份',
    city VARCHAR(50) NOT NULL COMMENT '店铺所在城市',
    district VARCHAR(50) NOT NULL COMMENT '店铺所在区县',
    detail_address VARCHAR(255) NOT NULL COMMENT '店铺详细地址，用于配送距离计算和后台管理',
    longitude DECIMAL(10, 6) DEFAULT NULL COMMENT '店铺经度，用于地图定位和配送范围计算',
    latitude DECIMAL(10, 6) DEFAULT NULL COMMENT '店铺纬度，用于地图定位和配送范围计算',
    business_start_time TIME NOT NULL COMMENT '每日营业开始时间，例如09:00:00',
    business_end_time TIME NOT NULL COMMENT '每日营业结束时间，例如22:00:00',
    minimum_order_amount DECIMAL(10, 2) NOT NULL DEFAULT 0.00 COMMENT '起送金额，订单商品金额达到该值才允许提交',
    delivery_fee DECIMAL(10, 2) NOT NULL DEFAULT 0.00 COMMENT '基础配送费，下单时计入订单总金额',
    average_score DECIMAL(3, 2) NOT NULL DEFAULT 5.00 COMMENT '店铺平均评分，来源于用户评价统计，满分5分',
    monthly_sales INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '店铺月销量，用于前端排序和展示',
    shop_status TINYINT NOT NULL DEFAULT 1 COMMENT '店铺状态：0停业，1营业，2休息，3审核中',
    create_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间，记录数据首次写入时间',
    update_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间，记录数据最后一次修改时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_shop_name (shop_name),
    KEY idx_shop_owner_user_id (owner_user_id),
    KEY idx_shop_status_score (shop_status, average_score),
    KEY idx_shop_city_district (city, district),
    CONSTRAINT fk_shop_owner_user_id FOREIGN KEY (owner_user_id) REFERENCES sys_user (id),
    CONSTRAINT chk_shop_amount CHECK (minimum_order_amount >= 0 AND delivery_fee >= 0),
    CONSTRAINT chk_shop_score CHECK (average_score >= 0 AND average_score <= 5),
    CONSTRAINT chk_shop_status CHECK (shop_status IN (0, 1, 2, 3)),
    CONSTRAINT chk_shop_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='店铺表，存储外卖商家基础信息、营业状态和配送配置';

CREATE TABLE dish_category (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '菜品分类主键ID，店铺内分类的唯一标识',
    shop_id BIGINT UNSIGNED NOT NULL COMMENT '所属店铺ID，关联shop.id，表示该分类属于哪个店铺',
    category_name VARCHAR(50) NOT NULL COMMENT '分类名称，例如热销、主食、饮品、套餐',
    sort_order INT NOT NULL DEFAULT 0 COMMENT '排序值，数值越小越靠前展示',
    category_status TINYINT NOT NULL DEFAULT 1 COMMENT '分类状态：0禁用，1启用',
    create_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间，记录数据首次写入时间',
    update_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间，记录数据最后一次修改时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_dish_category_shop_name (shop_id, category_name),
    KEY idx_dish_category_shop_sort (shop_id, sort_order),
    CONSTRAINT fk_dish_category_shop_id FOREIGN KEY (shop_id) REFERENCES shop (id),
    CONSTRAINT chk_dish_category_status CHECK (category_status IN (0, 1)),
    CONSTRAINT chk_dish_category_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='菜品分类表，存储店铺下的菜品分类信息';

CREATE TABLE dish (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '菜品主键ID，菜品的唯一标识',
    shop_id BIGINT UNSIGNED NOT NULL COMMENT '所属店铺ID，关联shop.id，表示菜品属于哪个店铺',
    category_id BIGINT UNSIGNED NOT NULL COMMENT '所属分类ID，关联dish_category.id，表示菜品所在分类',
    dish_name VARCHAR(100) NOT NULL COMMENT '菜品名称，用于前端展示、搜索和订单明细',
    dish_description VARCHAR(500) DEFAULT NULL COMMENT '菜品描述，说明口味、食材、规格等信息',
    dish_image VARCHAR(255) DEFAULT NULL COMMENT '菜品图片地址，用于菜单页面展示',
    price DECIMAL(10, 2) NOT NULL COMMENT '菜品销售单价，单位元，下单时写入订单明细快照',
    original_price DECIMAL(10, 2) DEFAULT NULL COMMENT '菜品原价，存在促销时用于展示划线价',
    stock_quantity INT NOT NULL DEFAULT 9999 COMMENT '库存数量，适用于限量商品，普通菜品可设置较大值',
    sales_count INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '菜品累计销量，用于热销排序和统计',
    packing_fee DECIMAL(10, 2) NOT NULL DEFAULT 0.00 COMMENT '单份打包费，下单时按购买数量计入订单金额',
    taste_tag VARCHAR(100) DEFAULT NULL COMMENT '口味标签，例如微辣、清淡、甜口，用于筛选和展示',
    sort_order INT NOT NULL DEFAULT 0 COMMENT '排序值，数值越小越靠前展示',
    dish_status TINYINT NOT NULL DEFAULT 1 COMMENT '菜品状态：0下架，1上架，2售罄',
    create_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间，记录数据首次写入时间',
    update_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间，记录数据最后一次修改时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_dish_shop_name (shop_id, dish_name),
    KEY idx_dish_category_id (category_id),
    KEY idx_dish_shop_status_sort (shop_id, dish_status, sort_order),
    KEY idx_dish_sales_count (sales_count),
    CONSTRAINT fk_dish_shop_id FOREIGN KEY (shop_id) REFERENCES shop (id),
    CONSTRAINT fk_dish_category_id FOREIGN KEY (category_id) REFERENCES dish_category (id),
    CONSTRAINT chk_dish_price CHECK (price >= 0 AND (original_price IS NULL OR original_price >= 0) AND packing_fee >= 0),
    CONSTRAINT chk_dish_stock CHECK (stock_quantity >= 0),
    CONSTRAINT chk_dish_status CHECK (dish_status IN (0, 1, 2)),
    CONSTRAINT chk_dish_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='菜品表，存储店铺可售卖菜品、价格、库存和上下架状态';

CREATE TABLE shopping_cart (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '购物车主键ID，购物车条目的唯一标识',
    user_id BIGINT UNSIGNED NOT NULL COMMENT '顾客用户ID，关联sys_user.id，表示购物车归属用户',
    shop_id BIGINT UNSIGNED NOT NULL COMMENT '店铺ID，关联shop.id，便于按店铺提交订单',
    dish_id BIGINT UNSIGNED NOT NULL COMMENT '菜品ID，关联dish.id，表示加入购物车的菜品',
    quantity INT NOT NULL DEFAULT 1 COMMENT '购买数量，必须大于0',
    selected TINYINT NOT NULL DEFAULT 1 COMMENT '是否选中结算：0未选中，1已选中',
    remark VARCHAR(200) DEFAULT NULL COMMENT '购物车菜品备注，例如不要香菜、少辣',
    create_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间，记录数据首次写入时间',
    update_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间，记录数据最后一次修改时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_cart_user_dish_deleted (user_id, dish_id, is_deleted),
    KEY idx_cart_user_shop (user_id, shop_id, is_deleted),
    KEY idx_cart_dish_id (dish_id),
    CONSTRAINT fk_cart_user_id FOREIGN KEY (user_id) REFERENCES sys_user (id),
    CONSTRAINT fk_cart_shop_id FOREIGN KEY (shop_id) REFERENCES shop (id),
    CONSTRAINT fk_cart_dish_id FOREIGN KEY (dish_id) REFERENCES dish (id),
    CONSTRAINT chk_cart_quantity CHECK (quantity > 0),
    CONSTRAINT chk_cart_selected CHECK (selected IN (0, 1)),
    CONSTRAINT chk_cart_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='购物车表，存储顾客临时选择的菜品和数量';

CREATE TABLE order_info (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '订单主键ID，订单的唯一标识',
    order_no VARCHAR(32) NOT NULL COMMENT '订单编号，业务唯一，用于支付、查询和客服沟通',
    user_id BIGINT UNSIGNED NOT NULL COMMENT '下单顾客用户ID，关联sys_user.id',
    shop_id BIGINT UNSIGNED NOT NULL COMMENT '订单所属店铺ID，关联shop.id',
    address_id BIGINT UNSIGNED DEFAULT NULL COMMENT '用户地址ID，关联user_address.id，允许为空以保留历史订单',
    receiver_name VARCHAR(50) NOT NULL COMMENT '订单收货人姓名快照，避免用户修改地址后影响历史订单',
    receiver_phone VARCHAR(20) NOT NULL COMMENT '订单收货人手机号快照，避免用户修改地址后影响历史订单',
    receiver_address VARCHAR(300) NOT NULL COMMENT '订单完整收货地址快照，包含省市区和详细地址',
    order_status TINYINT NOT NULL DEFAULT 10 COMMENT '订单状态：10待支付，20已支付待接单，30商家已接单，40配送中，50已完成，60已取消，70已退款',
    pay_status TINYINT NOT NULL DEFAULT 0 COMMENT '支付状态：0未支付，1已支付，2已退款',
    delivery_type TINYINT NOT NULL DEFAULT 1 COMMENT '配送方式：1平台配送，2商家配送，3到店自取',
    remark VARCHAR(300) DEFAULT NULL COMMENT '订单备注，例如口味要求、餐具数量、配送要求',
    dish_amount DECIMAL(10, 2) NOT NULL DEFAULT 0.00 COMMENT '菜品金额合计，不包含配送费和优惠',
    packing_amount DECIMAL(10, 2) NOT NULL DEFAULT 0.00 COMMENT '打包费合计，来源于订单明细打包费乘以数量',
    delivery_fee DECIMAL(10, 2) NOT NULL DEFAULT 0.00 COMMENT '配送费金额，下单时根据店铺配置或距离计算',
    discount_amount DECIMAL(10, 2) NOT NULL DEFAULT 0.00 COMMENT '优惠金额，例如满减、优惠券抵扣',
    total_amount DECIMAL(10, 2) NOT NULL DEFAULT 0.00 COMMENT '应付总金额，通常为菜品金额加打包费加配送费减优惠',
    paid_amount DECIMAL(10, 2) NOT NULL DEFAULT 0.00 COMMENT '实际支付金额，支付成功后记录支付渠道返回的金额',
    cancel_reason VARCHAR(200) DEFAULT NULL COMMENT '订单取消原因，由用户、商家或系统取消时填写',
    paid_time DATETIME(3) DEFAULT NULL COMMENT '支付成功时间，未支付时为空',
    completed_time DATETIME(3) DEFAULT NULL COMMENT '订单完成时间，用于统计履约时长和销量',
    create_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间，记录数据首次写入时间',
    update_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间，记录数据最后一次修改时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_order_info_order_no (order_no),
    KEY idx_order_info_user_time (user_id, create_time),
    KEY idx_order_info_shop_status (shop_id, order_status),
    KEY idx_order_info_address_id (address_id),
    KEY idx_order_info_pay_status (pay_status),
    CONSTRAINT fk_order_info_user_id FOREIGN KEY (user_id) REFERENCES sys_user (id),
    CONSTRAINT fk_order_info_shop_id FOREIGN KEY (shop_id) REFERENCES shop (id),
    CONSTRAINT fk_order_info_address_id FOREIGN KEY (address_id) REFERENCES user_address (id),
    CONSTRAINT chk_order_info_status CHECK (order_status IN (10, 20, 30, 40, 50, 60, 70)),
    CONSTRAINT chk_order_info_pay_status CHECK (pay_status IN (0, 1, 2)),
    CONSTRAINT chk_order_info_delivery_type CHECK (delivery_type IN (1, 2, 3)),
    CONSTRAINT chk_order_info_amount CHECK (dish_amount >= 0 AND packing_amount >= 0 AND delivery_fee >= 0 AND discount_amount >= 0 AND total_amount >= 0 AND paid_amount >= 0),
    CONSTRAINT chk_order_info_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='订单主表，存储订单状态、金额、收货信息和支付概要';

CREATE TABLE order_item (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '订单明细主键ID，订单中单个菜品行的唯一标识',
    order_id BIGINT UNSIGNED NOT NULL COMMENT '所属订单ID，关联order_info.id',
    dish_id BIGINT UNSIGNED DEFAULT NULL COMMENT '菜品ID，关联dish.id，允许为空以兼容菜品被删除后的历史订单',
    dish_name VARCHAR(100) NOT NULL COMMENT '菜品名称快照，下单时从菜品表复制',
    dish_image VARCHAR(255) DEFAULT NULL COMMENT '菜品图片快照，下单时从菜品表复制',
    unit_price DECIMAL(10, 2) NOT NULL COMMENT '下单时菜品单价快照，避免后续改价影响历史订单',
    packing_fee DECIMAL(10, 2) NOT NULL DEFAULT 0.00 COMMENT '下单时单份打包费快照',
    quantity INT NOT NULL COMMENT '购买数量，必须大于0',
    item_amount DECIMAL(10, 2) NOT NULL COMMENT '该明细菜品小计金额，通常为unit_price乘以quantity',
    item_remark VARCHAR(200) DEFAULT NULL COMMENT '该菜品备注，例如少盐、不要辣椒',
    create_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间，记录数据首次写入时间',
    update_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间，记录数据最后一次修改时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    KEY idx_order_item_order_id (order_id),
    KEY idx_order_item_dish_id (dish_id),
    CONSTRAINT fk_order_item_order_id FOREIGN KEY (order_id) REFERENCES order_info (id),
    CONSTRAINT fk_order_item_dish_id FOREIGN KEY (dish_id) REFERENCES dish (id),
    CONSTRAINT chk_order_item_quantity CHECK (quantity > 0),
    CONSTRAINT chk_order_item_amount CHECK (unit_price >= 0 AND packing_fee >= 0 AND item_amount >= 0),
    CONSTRAINT chk_order_item_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='订单明细表，存储订单包含的菜品快照、数量和小计金额';

CREATE TABLE payment_record (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '支付记录主键ID，支付流水的唯一标识',
    order_id BIGINT UNSIGNED NOT NULL COMMENT '订单ID，关联order_info.id，一个订单通常对应一条成功支付记录',
    payment_no VARCHAR(64) NOT NULL COMMENT '系统支付流水号，业务唯一，用于对账和退款',
    channel_trade_no VARCHAR(100) DEFAULT NULL COMMENT '第三方支付平台交易号，例如支付宝或微信支付返回的流水号',
    pay_channel TINYINT NOT NULL COMMENT '支付渠道：1微信支付，2支付宝，3余额支付，4现金支付',
    pay_amount DECIMAL(10, 2) NOT NULL COMMENT '支付金额，单位元，应与订单实际支付金额保持一致',
    payment_status TINYINT NOT NULL DEFAULT 0 COMMENT '支付记录状态：0待支付，1支付成功，2支付失败，3已退款',
    pay_time DATETIME(3) DEFAULT NULL COMMENT '支付成功时间，支付未完成时为空',
    refund_amount DECIMAL(10, 2) NOT NULL DEFAULT 0.00 COMMENT '已退款金额，发生退款时累加记录',
    refund_time DATETIME(3) DEFAULT NULL COMMENT '最近一次退款时间，未退款时为空',
    notify_content VARCHAR(1000) DEFAULT NULL COMMENT '支付平台回调摘要内容，用于排查支付通知问题',
    create_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间，记录数据首次写入时间',
    update_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间，记录数据最后一次修改时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_payment_record_payment_no (payment_no),
    UNIQUE KEY uk_payment_record_order_id (order_id),
    KEY idx_payment_record_channel_trade_no (channel_trade_no),
    KEY idx_payment_record_status_time (payment_status, pay_time),
    CONSTRAINT fk_payment_record_order_id FOREIGN KEY (order_id) REFERENCES order_info (id),
    CONSTRAINT chk_payment_record_channel CHECK (pay_channel IN (1, 2, 3, 4)),
    CONSTRAINT chk_payment_record_status CHECK (payment_status IN (0, 1, 2, 3)),
    CONSTRAINT chk_payment_record_amount CHECK (pay_amount >= 0 AND refund_amount >= 0),
    CONSTRAINT chk_payment_record_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='支付记录表，存储订单支付流水、支付渠道、支付状态和退款信息';

CREATE TABLE delivery_record (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '配送记录主键ID，订单配送过程的唯一标识',
    order_id BIGINT UNSIGNED NOT NULL COMMENT '订单ID，关联order_info.id，一个配送订单对应一条配送记录',
    rider_user_id BIGINT UNSIGNED DEFAULT NULL COMMENT '配送员用户ID，关联sys_user.id，未分配配送员时为空',
    delivery_status TINYINT NOT NULL DEFAULT 0 COMMENT '配送状态：0待分配，1已接单，2取餐中，3配送中，4已送达，5配送取消',
    pickup_code VARCHAR(20) DEFAULT NULL COMMENT '取餐码，用于骑手到店取餐核验',
    expected_delivery_time DATETIME(3) DEFAULT NULL COMMENT '预计送达时间，用于前端展示和超时判断',
    assigned_time DATETIME(3) DEFAULT NULL COMMENT '配送员接单或系统分配时间',
    pickup_time DATETIME(3) DEFAULT NULL COMMENT '骑手取餐时间',
    delivered_time DATETIME(3) DEFAULT NULL COMMENT '订单实际送达时间',
    delivery_distance DECIMAL(10, 2) DEFAULT NULL COMMENT '配送距离，单位公里，用于配送费计算和履约分析',
    rider_remark VARCHAR(300) DEFAULT NULL COMMENT '配送备注，例如无法联系用户、已放门口',
    create_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间，记录数据首次写入时间',
    update_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间，记录数据最后一次修改时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_delivery_record_order_id (order_id),
    KEY idx_delivery_record_rider_status (rider_user_id, delivery_status),
    KEY idx_delivery_record_status_time (delivery_status, expected_delivery_time),
    CONSTRAINT fk_delivery_record_order_id FOREIGN KEY (order_id) REFERENCES order_info (id),
    CONSTRAINT fk_delivery_record_rider_user_id FOREIGN KEY (rider_user_id) REFERENCES sys_user (id),
    CONSTRAINT chk_delivery_record_status CHECK (delivery_status IN (0, 1, 2, 3, 4, 5)),
    CONSTRAINT chk_delivery_record_distance CHECK (delivery_distance IS NULL OR delivery_distance >= 0),
    CONSTRAINT chk_delivery_record_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='配送记录表，存储订单从分配骑手到送达的配送过程信息';

CREATE TABLE dish_review (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '评价主键ID，用户评价记录的唯一标识',
    order_id BIGINT UNSIGNED NOT NULL COMMENT '订单ID，关联order_info.id，一个订单完成后可评价一次',
    user_id BIGINT UNSIGNED NOT NULL COMMENT '评价用户ID，关联sys_user.id，表示评价由哪个顾客发布',
    shop_id BIGINT UNSIGNED NOT NULL COMMENT '被评价店铺ID，关联shop.id，用于店铺评分统计',
    rating TINYINT NOT NULL COMMENT '综合评分，1到5分，分数越高表示越满意',
    taste_score TINYINT DEFAULT NULL COMMENT '口味评分，1到5分，允许为空表示用户未单独评分',
    delivery_score TINYINT DEFAULT NULL COMMENT '配送评分，1到5分，允许为空表示用户未单独评分',
    content VARCHAR(1000) DEFAULT NULL COMMENT '评价文字内容，用于展示顾客对菜品、服务和配送的反馈',
    image_urls VARCHAR(1000) DEFAULT NULL COMMENT '评价图片地址集合，多个图片地址使用英文逗号分隔',
    reply_content VARCHAR(1000) DEFAULT NULL COMMENT '商家回复内容，用于商家对用户评价进行解释或致谢',
    reply_time DATETIME(3) DEFAULT NULL COMMENT '商家回复时间，未回复时为空',
    review_status TINYINT NOT NULL DEFAULT 1 COMMENT '评价状态：0隐藏，1展示',
    create_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间，记录数据首次写入时间',
    update_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间，记录数据最后一次修改时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_dish_review_order_id (order_id),
    KEY idx_dish_review_user_id (user_id),
    KEY idx_dish_review_shop_rating (shop_id, rating),
    KEY idx_dish_review_create_time (create_time),
    CONSTRAINT fk_dish_review_order_id FOREIGN KEY (order_id) REFERENCES order_info (id),
    CONSTRAINT fk_dish_review_user_id FOREIGN KEY (user_id) REFERENCES sys_user (id),
    CONSTRAINT fk_dish_review_shop_id FOREIGN KEY (shop_id) REFERENCES shop (id),
    CONSTRAINT chk_dish_review_rating CHECK (rating BETWEEN 1 AND 5),
    CONSTRAINT chk_dish_review_taste_score CHECK (taste_score IS NULL OR taste_score BETWEEN 1 AND 5),
    CONSTRAINT chk_dish_review_delivery_score CHECK (delivery_score IS NULL OR delivery_score BETWEEN 1 AND 5),
    CONSTRAINT chk_dish_review_status CHECK (review_status IN (0, 1)),
    CONSTRAINT chk_dish_review_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='菜品与店铺评价表，存储顾客对已完成订单的评分、文字评价和商家回复';
