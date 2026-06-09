SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

CREATE DATABASE IF NOT EXISTS second_hand_book_system
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_general_ci;

USE second_hand_book_system;

DROP TABLE IF EXISTS review;
DROP TABLE IF EXISTS payment_record;
DROP TABLE IF EXISTS order_item;
DROP TABLE IF EXISTS trade_order;
DROP TABLE IF EXISTS cart_item;
DROP TABLE IF EXISTS favorite;
DROP TABLE IF EXISTS book_image;
DROP TABLE IF EXISTS book;
DROP TABLE IF EXISTS book_category;
DROP TABLE IF EXISTS user_address;
DROP TABLE IF EXISTS sys_user;

SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE sys_user (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '用户主键ID，系统自动生成，唯一标识一个用户',
  username VARCHAR(50) NOT NULL COMMENT '登录用户名，系统内唯一，用于账号密码登录',
  password VARCHAR(100) NOT NULL COMMENT '登录密码密文，存储BCrypt等加密后的密码，不保存明文',
  nickname VARCHAR(50) NOT NULL COMMENT '用户昵称，用于页面展示和交易沟通',
  phone VARCHAR(20) DEFAULT NULL COMMENT '用户手机号，可用于登录、联系买卖双方和接收通知',
  email VARCHAR(100) DEFAULT NULL COMMENT '用户邮箱，可用于找回密码和接收系统通知',
  avatar_url VARCHAR(255) DEFAULT NULL COMMENT '用户头像图片访问地址，存储相对路径或完整URL',
  gender TINYINT NOT NULL DEFAULT 0 COMMENT '用户性别：0未知，1男，2女',
  role TINYINT NOT NULL DEFAULT 1 COMMENT '用户角色：1普通用户，2管理员',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '账号状态：0禁用，1正常',
  last_login_time DATETIME DEFAULT NULL COMMENT '最近一次登录时间，用于安全审计和活跃度统计',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录数据首次写入时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录数据最近一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标记：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_sys_user_username (username),
  UNIQUE KEY uk_sys_user_phone (phone),
  UNIQUE KEY uk_sys_user_email (email),
  KEY idx_sys_user_status (status),
  KEY idx_sys_user_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='系统用户表，存储买家、卖家和管理员的基础账号信息';

CREATE TABLE user_address (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '地址主键ID，系统自动生成，唯一标识一条收货地址',
  user_id BIGINT UNSIGNED NOT NULL COMMENT '所属用户ID，关联sys_user.id',
  receiver_name VARCHAR(50) NOT NULL COMMENT '收货人姓名，用于订单配送信息展示',
  receiver_phone VARCHAR(20) NOT NULL COMMENT '收货人手机号，用于配送联系',
  province VARCHAR(50) NOT NULL COMMENT '收货地址所在省份',
  city VARCHAR(50) NOT NULL COMMENT '收货地址所在城市',
  district VARCHAR(50) NOT NULL COMMENT '收货地址所在区县',
  detail_address VARCHAR(255) NOT NULL COMMENT '详细收货地址，包含街道、门牌号、学校宿舍等信息',
  postal_code VARCHAR(20) DEFAULT NULL COMMENT '邮政编码，非必填',
  is_default TINYINT NOT NULL DEFAULT 0 COMMENT '是否默认地址：0否，1是',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录数据首次写入时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录数据最近一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标记：0未删除，1已删除',
  PRIMARY KEY (id),
  KEY idx_user_address_user_id (user_id),
  KEY idx_user_address_default (user_id, is_default),
  CONSTRAINT fk_user_address_user_id FOREIGN KEY (user_id) REFERENCES sys_user (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='用户收货地址表，存储用户下单时可选择的配送地址';

CREATE TABLE book_category (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '分类主键ID，系统自动生成，唯一标识一个图书分类',
  parent_id BIGINT UNSIGNED DEFAULT NULL COMMENT '父级分类ID，关联book_category.id；为空表示一级分类',
  category_name VARCHAR(50) NOT NULL COMMENT '分类名称，例如计算机、文学、考研教材等',
  category_code VARCHAR(50) NOT NULL COMMENT '分类编码，系统内唯一，用于前后端稳定识别分类',
  sort_order INT NOT NULL DEFAULT 0 COMMENT '排序值，数值越小在页面展示越靠前',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '分类状态：0禁用，1启用',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录数据首次写入时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录数据最近一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标记：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_book_category_code (category_code),
  KEY idx_book_category_parent_id (parent_id),
  KEY idx_book_category_status_sort (status, sort_order),
  CONSTRAINT fk_book_category_parent_id FOREIGN KEY (parent_id) REFERENCES book_category (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='图书分类表，支持一级和二级分类，用于二手书检索和发布归类';

CREATE TABLE book (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '图书主键ID，系统自动生成，唯一标识一本发布的二手书',
  seller_id BIGINT UNSIGNED NOT NULL COMMENT '卖家用户ID，关联sys_user.id，表示该书的发布者',
  category_id BIGINT UNSIGNED NOT NULL COMMENT '图书分类ID，关联book_category.id',
  title VARCHAR(100) NOT NULL COMMENT '图书标题，通常为书名或教材名称',
  author VARCHAR(100) DEFAULT NULL COMMENT '图书作者，可为空',
  publisher VARCHAR(100) DEFAULT NULL COMMENT '出版社名称，可为空',
  isbn VARCHAR(20) DEFAULT NULL COMMENT 'ISBN书号，用于精确识别图书版本',
  original_price DECIMAL(10,2) DEFAULT NULL COMMENT '图书原价，单位元，用于买家参考',
  sale_price DECIMAL(10,2) NOT NULL COMMENT '二手出售价格，单位元，下单时以该价格生成订单明细',
  stock INT NOT NULL DEFAULT 1 COMMENT '可售库存数量，普通二手书通常为1，教材批量出售可大于1',
  condition_level TINYINT NOT NULL DEFAULT 3 COMMENT '成色等级：1全新，2九成新，3八成新，4七成新，5明显使用痕迹',
  description VARCHAR(1000) DEFAULT NULL COMMENT '图书详情描述，包含划线、笔记、破损、附赠资料等说明',
  campus VARCHAR(100) DEFAULT NULL COMMENT '所在校区或交易地点，便于同校线下交易',
  view_count INT NOT NULL DEFAULT 0 COMMENT '浏览次数，用于热度统计',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '图书状态：0下架，1在售，2已售罄，3待审核，4审核不通过',
  audit_remark VARCHAR(255) DEFAULT NULL COMMENT '审核备注，管理员审核不通过时填写原因',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录图书首次发布的时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录图书信息最近一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标记：0未删除，1已删除',
  PRIMARY KEY (id),
  KEY idx_book_seller_id (seller_id),
  KEY idx_book_category_id (category_id),
  KEY idx_book_status_price (status, sale_price),
  KEY idx_book_title (title),
  KEY idx_book_isbn (isbn),
  CONSTRAINT fk_book_seller_id FOREIGN KEY (seller_id) REFERENCES sys_user (id),
  CONSTRAINT fk_book_category_id FOREIGN KEY (category_id) REFERENCES book_category (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='二手书商品表，存储用户发布出售的图书基础信息和交易状态';

CREATE TABLE book_image (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '图片主键ID，系统自动生成，唯一标识一张图书图片',
  book_id BIGINT UNSIGNED NOT NULL COMMENT '所属图书ID，关联book.id',
  image_url VARCHAR(255) NOT NULL COMMENT '图书图片访问地址，存储封面或实拍图路径',
  sort_order INT NOT NULL DEFAULT 0 COMMENT '图片排序值，数值越小展示越靠前',
  is_cover TINYINT NOT NULL DEFAULT 0 COMMENT '是否封面图：0否，1是',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录图片首次上传时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录图片信息最近一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标记：0未删除，1已删除',
  PRIMARY KEY (id),
  KEY idx_book_image_book_id (book_id),
  KEY idx_book_image_cover (book_id, is_cover),
  CONSTRAINT fk_book_image_book_id FOREIGN KEY (book_id) REFERENCES book (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='图书图片表，存储二手书封面和详情实拍图片';

CREATE TABLE favorite (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '收藏主键ID，系统自动生成，唯一标识一条收藏记录',
  user_id BIGINT UNSIGNED NOT NULL COMMENT '收藏用户ID，关联sys_user.id',
  book_id BIGINT UNSIGNED NOT NULL COMMENT '被收藏图书ID，关联book.id',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录用户收藏图书的时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录收藏记录最近一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标记：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_favorite_user_book (user_id, book_id),
  KEY idx_favorite_book_id (book_id),
  CONSTRAINT fk_favorite_user_id FOREIGN KEY (user_id) REFERENCES sys_user (id),
  CONSTRAINT fk_favorite_book_id FOREIGN KEY (book_id) REFERENCES book (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='图书收藏表，记录用户关注或收藏的二手书';

CREATE TABLE cart_item (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '购物车明细主键ID，系统自动生成，唯一标识一条购物车记录',
  user_id BIGINT UNSIGNED NOT NULL COMMENT '购物车所属用户ID，关联sys_user.id',
  book_id BIGINT UNSIGNED NOT NULL COMMENT '购物车中的图书ID，关联book.id',
  quantity INT NOT NULL DEFAULT 1 COMMENT '购买数量，必须大于0且不能超过图书库存',
  checked TINYINT NOT NULL DEFAULT 1 COMMENT '是否选中结算：0未选中，1已选中',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录加入购物车的时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录购物车数量或选中状态最近一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标记：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_cart_item_user_book (user_id, book_id),
  KEY idx_cart_item_book_id (book_id),
  KEY idx_cart_item_user_checked (user_id, checked),
  CONSTRAINT fk_cart_item_user_id FOREIGN KEY (user_id) REFERENCES sys_user (id),
  CONSTRAINT fk_cart_item_book_id FOREIGN KEY (book_id) REFERENCES book (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='购物车明细表，存储用户临时选择但尚未下单的二手书';

CREATE TABLE trade_order (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '订单主键ID，系统自动生成，唯一标识一笔交易订单',
  order_no VARCHAR(32) NOT NULL COMMENT '订单编号，业务唯一，用于支付、查询和售后关联',
  buyer_id BIGINT UNSIGNED NOT NULL COMMENT '买家用户ID，关联sys_user.id',
  seller_id BIGINT UNSIGNED NOT NULL COMMENT '卖家用户ID，关联sys_user.id；一个订单只对应一个卖家',
  address_id BIGINT UNSIGNED DEFAULT NULL COMMENT '收货地址ID，关联user_address.id；线下自提订单可为空',
  total_amount DECIMAL(10,2) NOT NULL COMMENT '订单商品总金额，单位元，不含运费优惠时等于各明细小计之和',
  freight_amount DECIMAL(10,2) NOT NULL DEFAULT 0.00 COMMENT '运费金额，单位元，线下交易或包邮时为0',
  pay_amount DECIMAL(10,2) NOT NULL COMMENT '应付金额，单位元，通常为商品总额加运费',
  trade_type TINYINT NOT NULL DEFAULT 1 COMMENT '交易方式：1线上邮寄，2线下自提',
  pay_status TINYINT NOT NULL DEFAULT 0 COMMENT '支付状态：0未支付，1已支付，2已退款',
  order_status TINYINT NOT NULL DEFAULT 0 COMMENT '订单状态：0待付款，1待发货，2待收货，3已完成，4已取消，5退款中，6已退款',
  buyer_remark VARCHAR(255) DEFAULT NULL COMMENT '买家下单备注，例如希望发货时间或线下交易地点',
  cancel_reason VARCHAR(255) DEFAULT NULL COMMENT '订单取消原因，由买家、卖家或系统取消时记录',
  pay_time DATETIME DEFAULT NULL COMMENT '支付完成时间',
  ship_time DATETIME DEFAULT NULL COMMENT '卖家发货时间',
  finish_time DATETIME DEFAULT NULL COMMENT '订单完成时间，买家确认收货或系统自动完成时记录',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录订单生成时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录订单状态最近一次变化时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标记：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_trade_order_order_no (order_no),
  KEY idx_trade_order_buyer_id (buyer_id),
  KEY idx_trade_order_seller_id (seller_id),
  KEY idx_trade_order_address_id (address_id),
  KEY idx_trade_order_status_time (order_status, create_time),
  CONSTRAINT fk_trade_order_buyer_id FOREIGN KEY (buyer_id) REFERENCES sys_user (id),
  CONSTRAINT fk_trade_order_seller_id FOREIGN KEY (seller_id) REFERENCES sys_user (id),
  CONSTRAINT fk_trade_order_address_id FOREIGN KEY (address_id) REFERENCES user_address (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='交易订单表，记录买家向卖家购买二手书形成的订单主信息';

CREATE TABLE order_item (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '订单明细主键ID，系统自动生成，唯一标识订单中的一本图书明细',
  order_id BIGINT UNSIGNED NOT NULL COMMENT '所属订单ID，关联trade_order.id',
  book_id BIGINT UNSIGNED NOT NULL COMMENT '购买图书ID，关联book.id',
  seller_id BIGINT UNSIGNED NOT NULL COMMENT '卖家用户ID，关联sys_user.id，冗余用于统计卖家销量',
  book_title VARCHAR(100) NOT NULL COMMENT '下单时图书标题快照，避免后续图书改名影响历史订单',
  book_cover_url VARCHAR(255) DEFAULT NULL COMMENT '下单时图书封面快照，用于订单列表展示',
  unit_price DECIMAL(10,2) NOT NULL COMMENT '下单时单价，单位元，保存价格快照',
  quantity INT NOT NULL DEFAULT 1 COMMENT '购买数量，必须大于0',
  subtotal_amount DECIMAL(10,2) NOT NULL COMMENT '明细小计金额，单位元，等于unit_price乘quantity',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录订单明细生成时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录订单明细最近一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标记：0未删除，1已删除',
  PRIMARY KEY (id),
  KEY idx_order_item_order_id (order_id),
  KEY idx_order_item_book_id (book_id),
  KEY idx_order_item_seller_id (seller_id),
  CONSTRAINT fk_order_item_order_id FOREIGN KEY (order_id) REFERENCES trade_order (id),
  CONSTRAINT fk_order_item_book_id FOREIGN KEY (book_id) REFERENCES book (id),
  CONSTRAINT fk_order_item_seller_id FOREIGN KEY (seller_id) REFERENCES sys_user (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='订单明细表，记录订单中每本二手书的价格快照和购买数量';

CREATE TABLE payment_record (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '支付记录主键ID，系统自动生成，唯一标识一次支付流水',
  order_id BIGINT UNSIGNED NOT NULL COMMENT '所属订单ID，关联trade_order.id',
  order_no VARCHAR(32) NOT NULL COMMENT '订单编号快照，关联trade_order.order_no，便于与第三方支付流水对账',
  pay_no VARCHAR(64) DEFAULT NULL COMMENT '支付流水号，由支付平台或模拟支付模块生成',
  pay_channel TINYINT NOT NULL DEFAULT 1 COMMENT '支付渠道：1余额支付，2支付宝，3微信支付，4线下支付',
  pay_amount DECIMAL(10,2) NOT NULL COMMENT '实际支付金额，单位元',
  pay_status TINYINT NOT NULL DEFAULT 0 COMMENT '支付流水状态：0待支付，1支付成功，2支付失败，3已退款',
  pay_time DATETIME DEFAULT NULL COMMENT '支付成功时间',
  refund_time DATETIME DEFAULT NULL COMMENT '退款完成时间',
  remark VARCHAR(255) DEFAULT NULL COMMENT '支付备注，记录失败原因、退款说明或对账说明',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录支付流水创建时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录支付流水最近一次状态变化时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标记：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_payment_record_pay_no (pay_no),
  KEY idx_payment_record_order_id (order_id),
  KEY idx_payment_record_order_no (order_no),
  KEY idx_payment_record_status_time (pay_status, create_time),
  CONSTRAINT fk_payment_record_order_id FOREIGN KEY (order_id) REFERENCES trade_order (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='支付记录表，记录订单支付、失败和退款等资金流水信息';

CREATE TABLE review (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '评价主键ID，系统自动生成，唯一标识一条交易评价',
  order_id BIGINT UNSIGNED NOT NULL COMMENT '所属订单ID，关联trade_order.id',
  book_id BIGINT UNSIGNED NOT NULL COMMENT '被评价图书ID，关联book.id',
  buyer_id BIGINT UNSIGNED NOT NULL COMMENT '评价人用户ID，关联sys_user.id，通常为买家',
  seller_id BIGINT UNSIGNED NOT NULL COMMENT '被评价卖家用户ID，关联sys_user.id',
  score TINYINT NOT NULL COMMENT '评分：1至5分，分数越高表示交易体验越好',
  content VARCHAR(500) DEFAULT NULL COMMENT '评价内容，买家对图书成色、发货速度、卖家服务等进行描述',
  reply_content VARCHAR(500) DEFAULT NULL COMMENT '卖家回复内容，可用于解释或感谢买家评价',
  reply_time DATETIME DEFAULT NULL COMMENT '卖家回复时间',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '评价状态：0隐藏，1展示',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录买家提交评价的时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录评价或回复最近一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标记：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_review_order_book_buyer (order_id, book_id, buyer_id),
  KEY idx_review_book_id (book_id),
  KEY idx_review_buyer_id (buyer_id),
  KEY idx_review_seller_id (seller_id),
  KEY idx_review_score (score),
  CONSTRAINT fk_review_order_id FOREIGN KEY (order_id) REFERENCES trade_order (id),
  CONSTRAINT fk_review_book_id FOREIGN KEY (book_id) REFERENCES book (id),
  CONSTRAINT fk_review_buyer_id FOREIGN KEY (buyer_id) REFERENCES sys_user (id),
  CONSTRAINT fk_review_seller_id FOREIGN KEY (seller_id) REFERENCES sys_user (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='交易评价表，记录买家完成订单后对图书和卖家的评价信息';
