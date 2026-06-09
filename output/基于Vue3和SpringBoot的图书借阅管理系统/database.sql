SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

DROP DATABASE IF EXISTS book_borrow_system;
CREATE DATABASE book_borrow_system
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_general_ci;

USE book_borrow_system;

DROP TABLE IF EXISTS fine_record;
DROP TABLE IF EXISTS reservation;
DROP TABLE IF EXISTS borrow_record;
DROP TABLE IF EXISTS book_copy;
DROP TABLE IF EXISTS book;
DROP TABLE IF EXISTS publisher;
DROP TABLE IF EXISTS book_category;
DROP TABLE IF EXISTS sys_user_role;
DROP TABLE IF EXISTS sys_role;
DROP TABLE IF EXISTS sys_user;
DROP TABLE IF EXISTS announcement;

SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE sys_user (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '用户主键ID，系统内唯一标识一个登录账号',
  username VARCHAR(50) NOT NULL COMMENT '登录用户名，用于系统登录，要求全库唯一',
  password VARCHAR(100) NOT NULL COMMENT '登录密码密文，建议后端使用BCrypt等算法加密后存储',
  real_name VARCHAR(50) NOT NULL COMMENT '真实姓名，用于借阅登记、后台管理和页面展示',
  student_no VARCHAR(30) DEFAULT NULL COMMENT '学号或工号，读者为学号，管理员或教师可为空',
  phone VARCHAR(20) DEFAULT NULL COMMENT '手机号码，用于联系读者和逾期提醒',
  email VARCHAR(100) DEFAULT NULL COMMENT '电子邮箱，用于接收系统通知，可为空',
  gender TINYINT NOT NULL DEFAULT 0 COMMENT '性别：0未知，1男，2女',
  user_type TINYINT NOT NULL DEFAULT 1 COMMENT '用户类型：1读者，2管理员',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '账号状态：0禁用，1正常',
  max_borrow_count INT NOT NULL DEFAULT 5 COMMENT '最大可借图书数量，用于限制读者同时借阅册数',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录该用户账号首次写入数据库的时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录该用户账号最近一次被修改的时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_sys_user_username (username),
  UNIQUE KEY uk_sys_user_student_no (student_no),
  KEY idx_sys_user_real_name (real_name),
  KEY idx_sys_user_phone (phone),
  KEY idx_sys_user_status (status),
  CONSTRAINT chk_sys_user_gender CHECK (gender IN (0, 1, 2)),
  CONSTRAINT chk_sys_user_type CHECK (user_type IN (1, 2)),
  CONSTRAINT chk_sys_user_status CHECK (status IN (0, 1)),
  CONSTRAINT chk_sys_user_deleted CHECK (is_deleted IN (0, 1)),
  CONSTRAINT chk_sys_user_max_borrow_count CHECK (max_borrow_count >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='系统用户表，存储读者和管理员的基础账号信息';

CREATE TABLE sys_role (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '角色主键ID，系统内唯一标识一个权限角色',
  role_code VARCHAR(50) NOT NULL COMMENT '角色编码，例如ADMIN、READER，用于后端权限判断',
  role_name VARCHAR(50) NOT NULL COMMENT '角色名称，例如系统管理员、普通读者，用于页面展示',
  description VARCHAR(255) DEFAULT NULL COMMENT '角色说明，描述该角色可执行的业务范围',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '角色状态：0禁用，1启用',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录角色首次创建时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录角色最近一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_sys_role_code (role_code),
  UNIQUE KEY uk_sys_role_name (role_name),
  KEY idx_sys_role_status (status),
  CONSTRAINT chk_sys_role_status CHECK (status IN (0, 1)),
  CONSTRAINT chk_sys_role_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='系统角色表，存储管理员和读者等权限角色信息';

CREATE TABLE sys_user_role (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '用户角色关系主键ID，唯一标识一条用户与角色的绑定记录',
  user_id BIGINT UNSIGNED NOT NULL COMMENT '用户ID，关联sys_user.id，表示被授权的用户',
  role_id BIGINT UNSIGNED NOT NULL COMMENT '角色ID，关联sys_role.id，表示授予用户的角色',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录用户角色关系建立时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录用户角色关系最近一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_sys_user_role_user_role (user_id, role_id),
  KEY idx_sys_user_role_role_id (role_id),
  CONSTRAINT fk_sys_user_role_user_id FOREIGN KEY (user_id) REFERENCES sys_user (id),
  CONSTRAINT fk_sys_user_role_role_id FOREIGN KEY (role_id) REFERENCES sys_role (id),
  CONSTRAINT chk_sys_user_role_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='用户角色关联表，用于实现用户与角色的多对多关系';

CREATE TABLE book_category (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '图书分类主键ID，唯一标识一个分类',
  parent_id BIGINT UNSIGNED DEFAULT NULL COMMENT '父级分类ID，关联book_category.id，为空表示一级分类',
  category_code VARCHAR(50) NOT NULL COMMENT '分类编码，例如TP、I247，用于分类快速检索和业务识别',
  category_name VARCHAR(100) NOT NULL COMMENT '分类名称，例如计算机技术、文学小说',
  sort_order INT NOT NULL DEFAULT 0 COMMENT '排序值，数值越小在页面展示越靠前',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '分类状态：0禁用，1启用',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录分类首次创建时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录分类最近一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_book_category_code (category_code),
  KEY idx_book_category_parent_id (parent_id),
  KEY idx_book_category_name (category_name),
  KEY idx_book_category_status (status),
  CONSTRAINT fk_book_category_parent_id FOREIGN KEY (parent_id) REFERENCES book_category (id),
  CONSTRAINT chk_book_category_status CHECK (status IN (0, 1)),
  CONSTRAINT chk_book_category_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='图书分类表，维护图书的层级分类信息';

CREATE TABLE publisher (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '出版社主键ID，唯一标识一个出版社',
  publisher_name VARCHAR(150) NOT NULL COMMENT '出版社名称，例如人民邮电出版社，用于图书信息展示',
  contact_person VARCHAR(50) DEFAULT NULL COMMENT '出版社联系人姓名，可用于采购或馆藏维护联系',
  contact_phone VARCHAR(20) DEFAULT NULL COMMENT '出版社联系电话，可为空',
  address VARCHAR(255) DEFAULT NULL COMMENT '出版社地址，可用于基础资料记录',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '出版社状态：0停用，1启用',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录出版社资料首次创建时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录出版社资料最近一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_publisher_name (publisher_name),
  KEY idx_publisher_status (status),
  CONSTRAINT chk_publisher_status CHECK (status IN (0, 1)),
  CONSTRAINT chk_publisher_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='出版社表，存储图书出版社的基础信息';

CREATE TABLE book (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '图书主键ID，唯一标识一种图书书目',
  category_id BIGINT UNSIGNED NOT NULL COMMENT '分类ID，关联book_category.id，表示图书所属分类',
  publisher_id BIGINT UNSIGNED DEFAULT NULL COMMENT '出版社ID，关联publisher.id，表示图书所属出版社',
  isbn VARCHAR(20) NOT NULL COMMENT 'ISBN编号，国际标准书号，同一种图书唯一',
  book_name VARCHAR(200) NOT NULL COMMENT '图书名称，用于检索、展示和借阅记录回显',
  author VARCHAR(100) NOT NULL COMMENT '作者名称，多作者可用顿号或逗号分隔',
  translator VARCHAR(100) DEFAULT NULL COMMENT '译者名称，非译著可为空',
  publish_date DATE DEFAULT NULL COMMENT '出版日期，用于展示图书出版时间',
  price DECIMAL(10,2) NOT NULL DEFAULT 0.00 COMMENT '图书定价，单位元，用于馆藏资产统计',
  pages INT DEFAULT NULL COMMENT '图书页数，用于展示图书基本信息',
  language VARCHAR(30) NOT NULL DEFAULT '中文' COMMENT '图书语言，例如中文、英文、日文',
  description VARCHAR(1000) DEFAULT NULL COMMENT '图书简介，描述图书主要内容',
  cover_url VARCHAR(500) DEFAULT NULL COMMENT '封面图片地址，存储前端可访问的图片URL或相对路径',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '书目状态：0下架，1上架',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录书目信息首次创建时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录书目信息最近一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_book_isbn (isbn),
  KEY idx_book_category_id (category_id),
  KEY idx_book_publisher_id (publisher_id),
  KEY idx_book_name (book_name),
  KEY idx_book_author (author),
  KEY idx_book_status (status),
  CONSTRAINT fk_book_category_id FOREIGN KEY (category_id) REFERENCES book_category (id),
  CONSTRAINT fk_book_publisher_id FOREIGN KEY (publisher_id) REFERENCES publisher (id),
  CONSTRAINT chk_book_price CHECK (price >= 0),
  CONSTRAINT chk_book_pages CHECK (pages IS NULL OR pages > 0),
  CONSTRAINT chk_book_status CHECK (status IN (0, 1)),
  CONSTRAINT chk_book_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='图书书目表，存储图书的标准化书目信息，一条记录表示一种图书';

CREATE TABLE book_copy (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '图书副本主键ID，唯一标识馆内一本具体可借阅图书',
  book_id BIGINT UNSIGNED NOT NULL COMMENT '图书ID，关联book.id，表示该副本对应的书目',
  copy_code VARCHAR(50) NOT NULL COMMENT '馆藏条码号或副本编号，每一本实体书唯一，用于扫码借还',
  location VARCHAR(100) NOT NULL COMMENT '馆藏位置，例如A区-3层-2架，用于读者查找图书',
  acquisition_date DATE DEFAULT NULL COMMENT '入馆日期，记录该副本进入馆藏的日期',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '副本状态：1在馆可借，2借出，3维修，4丢失，5下架',
  remark VARCHAR(255) DEFAULT NULL COMMENT '副本备注，记录破损、调拨等特殊说明',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录图书副本首次入库时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录图书副本最近一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_book_copy_code (copy_code),
  KEY idx_book_copy_book_id (book_id),
  KEY idx_book_copy_status (status),
  KEY idx_book_copy_location (location),
  CONSTRAINT fk_book_copy_book_id FOREIGN KEY (book_id) REFERENCES book (id),
  CONSTRAINT chk_book_copy_status CHECK (status IN (1, 2, 3, 4, 5)),
  CONSTRAINT chk_book_copy_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='图书副本表，存储每一本实体馆藏图书的状态和位置';

CREATE TABLE borrow_record (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '借阅记录主键ID，唯一标识一次借书到还书的业务过程',
  user_id BIGINT UNSIGNED NOT NULL COMMENT '借阅用户ID，关联sys_user.id，表示办理借阅的读者',
  book_id BIGINT UNSIGNED NOT NULL COMMENT '图书ID，关联book.id，冗余保存书目信息便于统计和查询',
  copy_id BIGINT UNSIGNED NOT NULL COMMENT '图书副本ID，关联book_copy.id，表示被借出的具体实体书',
  borrow_time DATETIME NOT NULL COMMENT '借出时间，记录管理员或系统办理借书的时间',
  due_time DATETIME NOT NULL COMMENT '应还时间，根据借阅规则计算得到，用于逾期判断',
  return_time DATETIME DEFAULT NULL COMMENT '实际归还时间，未归还时为空',
  renew_count INT NOT NULL DEFAULT 0 COMMENT '续借次数，用于限制读者对同一本书的续借次数',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '借阅状态：1借阅中，2已归还，3已逾期，4丢失',
  operator_id BIGINT UNSIGNED DEFAULT NULL COMMENT '经办管理员ID，关联sys_user.id，记录办理借阅或归还的管理员',
  remark VARCHAR(255) DEFAULT NULL COMMENT '借阅备注，记录特殊借阅、损坏说明等信息',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录借阅记录首次创建时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录借阅记录最近一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  KEY idx_borrow_record_user_id (user_id),
  KEY idx_borrow_record_book_id (book_id),
  KEY idx_borrow_record_copy_id (copy_id),
  KEY idx_borrow_record_operator_id (operator_id),
  KEY idx_borrow_record_status (status),
  KEY idx_borrow_record_due_time (due_time),
  CONSTRAINT fk_borrow_record_user_id FOREIGN KEY (user_id) REFERENCES sys_user (id),
  CONSTRAINT fk_borrow_record_book_id FOREIGN KEY (book_id) REFERENCES book (id),
  CONSTRAINT fk_borrow_record_copy_id FOREIGN KEY (copy_id) REFERENCES book_copy (id),
  CONSTRAINT fk_borrow_record_operator_id FOREIGN KEY (operator_id) REFERENCES sys_user (id),
  CONSTRAINT chk_borrow_record_status CHECK (status IN (1, 2, 3, 4)),
  CONSTRAINT chk_borrow_record_renew_count CHECK (renew_count >= 0),
  CONSTRAINT chk_borrow_record_deleted CHECK (is_deleted IN (0, 1)),
  CONSTRAINT chk_borrow_record_time CHECK (due_time > borrow_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='借阅记录表，记录读者借书、续借、归还及逾期等核心业务数据';

CREATE TABLE reservation (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '预约记录主键ID，唯一标识一次图书预约业务',
  user_id BIGINT UNSIGNED NOT NULL COMMENT '预约用户ID，关联sys_user.id，表示发起预约的读者',
  book_id BIGINT UNSIGNED NOT NULL COMMENT '预约图书ID，关联book.id，表示预约的书目',
  reservation_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '预约时间，记录读者提交预约申请的时间',
  expire_time DATETIME NOT NULL COMMENT '预约过期时间，超过该时间未取书则预约失效',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '预约状态：1预约中，2已到书，3已借阅，4已取消，5已过期',
  notify_time DATETIME DEFAULT NULL COMMENT '通知时间，到书后系统通知读者取书的时间',
  remark VARCHAR(255) DEFAULT NULL COMMENT '预约备注，记录取消原因或管理员处理说明',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录预约记录首次创建时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录预约记录最近一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  KEY idx_reservation_user_id (user_id),
  KEY idx_reservation_book_id (book_id),
  KEY idx_reservation_status (status),
  KEY idx_reservation_expire_time (expire_time),
  CONSTRAINT fk_reservation_user_id FOREIGN KEY (user_id) REFERENCES sys_user (id),
  CONSTRAINT fk_reservation_book_id FOREIGN KEY (book_id) REFERENCES book (id),
  CONSTRAINT chk_reservation_status CHECK (status IN (1, 2, 3, 4, 5)),
  CONSTRAINT chk_reservation_deleted CHECK (is_deleted IN (0, 1)),
  CONSTRAINT chk_reservation_time CHECK (expire_time > reservation_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='图书预约表，记录读者对暂不可借图书的预约和到书通知状态';

CREATE TABLE fine_record (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '罚款记录主键ID，唯一标识一条逾期或损坏赔偿记录',
  borrow_id BIGINT UNSIGNED NOT NULL COMMENT '借阅记录ID，关联borrow_record.id，表示罚款来源的借阅业务',
  user_id BIGINT UNSIGNED NOT NULL COMMENT '用户ID，关联sys_user.id，表示需要缴纳罚款的读者',
  fine_type TINYINT NOT NULL COMMENT '罚款类型：1逾期罚款，2图书损坏，3图书丢失',
  amount DECIMAL(10,2) NOT NULL COMMENT '罚款金额，单位元，应大于等于0',
  paid_amount DECIMAL(10,2) NOT NULL DEFAULT 0.00 COMMENT '已支付金额，单位元，用于支持部分缴费记录',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '缴费状态：1未支付，2部分支付，3已支付，4已免除',
  generate_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '生成时间，记录罚款产生的时间',
  pay_time DATETIME DEFAULT NULL COMMENT '支付完成时间，未支付或未完成支付时为空',
  remark VARCHAR(255) DEFAULT NULL COMMENT '罚款备注，记录罚款原因、减免说明或支付流水号',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录罚款记录首次创建时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录罚款记录最近一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  KEY idx_fine_record_borrow_id (borrow_id),
  KEY idx_fine_record_user_id (user_id),
  KEY idx_fine_record_status (status),
  KEY idx_fine_record_generate_time (generate_time),
  CONSTRAINT fk_fine_record_borrow_id FOREIGN KEY (borrow_id) REFERENCES borrow_record (id),
  CONSTRAINT fk_fine_record_user_id FOREIGN KEY (user_id) REFERENCES sys_user (id),
  CONSTRAINT chk_fine_record_type CHECK (fine_type IN (1, 2, 3)),
  CONSTRAINT chk_fine_record_status CHECK (status IN (1, 2, 3, 4)),
  CONSTRAINT chk_fine_record_amount CHECK (amount >= 0),
  CONSTRAINT chk_fine_record_paid_amount CHECK (paid_amount >= 0 AND paid_amount <= amount),
  CONSTRAINT chk_fine_record_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='罚款记录表，记录逾期、损坏、丢失等产生的费用及缴费状态';

CREATE TABLE announcement (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '公告主键ID，唯一标识一条系统公告',
  title VARCHAR(200) NOT NULL COMMENT '公告标题，用于列表展示和读者快速了解公告内容',
  content TEXT NOT NULL COMMENT '公告正文，存储公告的完整内容',
  publisher_id BIGINT UNSIGNED NOT NULL COMMENT '发布人ID，关联sys_user.id，通常为管理员账号',
  publish_time DATETIME DEFAULT NULL COMMENT '发布时间，公告正式对读者可见的时间',
  status TINYINT NOT NULL DEFAULT 0 COMMENT '公告状态：0草稿，1已发布，2已下线',
  sort_order INT NOT NULL DEFAULT 0 COMMENT '排序值，数值越大越靠前，用于重要公告置顶',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录公告首次创建时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录公告最近一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  KEY idx_announcement_publisher_id (publisher_id),
  KEY idx_announcement_status (status),
  KEY idx_announcement_publish_time (publish_time),
  CONSTRAINT fk_announcement_publisher_id FOREIGN KEY (publisher_id) REFERENCES sys_user (id),
  CONSTRAINT chk_announcement_status CHECK (status IN (0, 1, 2)),
  CONSTRAINT chk_announcement_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='系统公告表，存储图书馆通知、借阅规则变更和维护公告';

INSERT INTO sys_role (role_code, role_name, description, status)
VALUES
('ADMIN', '系统管理员', '负责图书、读者、借阅、罚款和公告等后台管理操作', 1),
('READER', '普通读者', '可以查询图书、预约图书、查看个人借阅记录和罚款记录', 1);

INSERT INTO sys_user (
  username, password, real_name, student_no, phone, email, gender, user_type, status, max_borrow_count
)
VALUES
('admin', '$2a$10$abcdefghijklmnopqrstuuQK8x3G4e2Qwz7qkG9n9e9gqG9xq9bq9q', '系统管理员', NULL, '13800000000', 'admin@example.com', 0, 2, 1, 20);

INSERT INTO sys_user_role (user_id, role_id)
SELECT u.id, r.id
FROM sys_user u
JOIN sys_role r ON r.role_code = 'ADMIN'
WHERE u.username = 'admin';

INSERT INTO book_category (parent_id, category_code, category_name, sort_order, status)
VALUES
(NULL, 'TP', '计算机技术', 1, 1),
(NULL, 'I', '文学', 2, 1),
(NULL, 'F', '经济管理', 3, 1);

INSERT INTO publisher (publisher_name, contact_person, contact_phone, address, status)
VALUES
('人民邮电出版社', '资料管理员', '010-00000001', '北京市', 1),
('机械工业出版社', '资料管理员', '010-00000002', '北京市', 1);

INSERT INTO book (
  category_id, publisher_id, isbn, book_name, author, translator, publish_date, price, pages, language, description, cover_url, status
)
VALUES
(
  (SELECT id FROM book_category WHERE category_code = 'TP'),
  (SELECT id FROM publisher WHERE publisher_name = '人民邮电出版社'),
  '9787115546081',
  'Java核心技术',
  '凯·霍斯特曼',
  NULL,
  '2021-01-01',
  119.00,
  720,
  '中文',
  'Java程序设计基础与核心技术参考书，适合作为毕业设计后端开发参考资料',
  NULL,
  1
),
(
  (SELECT id FROM book_category WHERE category_code = 'TP'),
  (SELECT id FROM publisher WHERE publisher_name = '机械工业出版社'),
  '9787111636663',
  'Spring Boot实战',
  'Craig Walls',
  NULL,
  '2020-05-01',
  89.00,
  360,
  '中文',
  '介绍Spring Boot应用开发实践，适合Web系统开发学习',
  NULL,
  1
);

INSERT INTO book_copy (book_id, copy_code, location, acquisition_date, status, remark)
VALUES
((SELECT id FROM book WHERE isbn = '9787115546081'), 'TP-JAVA-0001', 'A区-3层-01架', CURDATE(), 1, '初始化馆藏'),
((SELECT id FROM book WHERE isbn = '9787115546081'), 'TP-JAVA-0002', 'A区-3层-01架', CURDATE(), 1, '初始化馆藏'),
((SELECT id FROM book WHERE isbn = '9787111636663'), 'TP-SPRING-0001', 'A区-3层-02架', CURDATE(), 1, '初始化馆藏');
