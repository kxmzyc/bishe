SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

DROP DATABASE IF EXISTS lost_found_platform;
CREATE DATABASE lost_found_platform
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_general_ci;

USE lost_found_platform;

DROP TABLE IF EXISTS user_favorite;
DROP TABLE IF EXISTS item_comment;
DROP TABLE IF EXISTS message_notice;
DROP TABLE IF EXISTS claim_application;
DROP TABLE IF EXISTS item_image;
DROP TABLE IF EXISTS found_item;
DROP TABLE IF EXISTS lost_item;
DROP TABLE IF EXISTS item_category;
DROP TABLE IF EXISTS campus_location;
DROP TABLE IF EXISTS college;
DROP TABLE IF EXISTS sys_user;

SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE sys_user (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '用户主键ID，系统内部唯一标识',
  username VARCHAR(50) NOT NULL COMMENT '登录用户名，支持学号、工号或自定义账号',
  password_hash VARCHAR(100) NOT NULL COMMENT '加密后的登录密码，禁止存储明文密码',
  real_name VARCHAR(30) NOT NULL COMMENT '用户真实姓名，用于失物招领联系和后台审核',
  student_no VARCHAR(30) DEFAULT NULL COMMENT '学生学号或教职工工号，用于校内身份识别',
  phone VARCHAR(20) DEFAULT NULL COMMENT '用户手机号，用于找回密码和招领联系',
  email VARCHAR(100) DEFAULT NULL COMMENT '用户邮箱，用于消息通知和身份补充',
  avatar_url VARCHAR(255) DEFAULT NULL COMMENT '用户头像图片访问地址',
  gender TINYINT NOT NULL DEFAULT 0 COMMENT '性别：0未知，1男，2女',
  user_type TINYINT NOT NULL DEFAULT 1 COMMENT '用户类型：1学生，2教师，3后勤人员，9系统管理员',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '账号状态：0禁用，1正常，2待审核',
  last_login_time DATETIME DEFAULT NULL COMMENT '最近一次登录时间',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_sys_user_username_deleted (username, is_deleted),
  UNIQUE KEY uk_sys_user_student_no_deleted (student_no, is_deleted),
  UNIQUE KEY uk_sys_user_phone_deleted (phone, is_deleted),
  KEY idx_sys_user_status (status),
  KEY idx_sys_user_user_type (user_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='系统用户表，存储学生、教师、后勤和管理员账号信息';

CREATE TABLE college (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '学院主键ID，系统内部唯一标识',
  college_code VARCHAR(30) NOT NULL COMMENT '学院编码，如CS、MATH，用于系统集成和快速检索',
  college_name VARCHAR(100) NOT NULL COMMENT '学院名称，如计算机学院、外国语学院',
  contact_phone VARCHAR(20) DEFAULT NULL COMMENT '学院办公联系电话，用于平台运营联系',
  sort_order INT NOT NULL DEFAULT 0 COMMENT '排序值，数值越小展示越靠前',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '学院状态：0停用，1启用',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_college_code_deleted (college_code, is_deleted),
  UNIQUE KEY uk_college_name_deleted (college_name, is_deleted),
  KEY idx_college_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='学院信息表，维护高校学院或部门基础数据';

CREATE TABLE campus_location (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '校内地点主键ID，系统内部唯一标识',
  college_id BIGINT UNSIGNED DEFAULT NULL COMMENT '所属学院ID，公共区域可为空',
  location_name VARCHAR(100) NOT NULL COMMENT '地点名称，如一食堂、图书馆二楼、教学楼A区',
  location_type TINYINT NOT NULL DEFAULT 1 COMMENT '地点类型：1教学楼，2宿舍区，3食堂，4图书馆，5操场，6办公楼，9其他',
  parent_id BIGINT UNSIGNED DEFAULT NULL COMMENT '父级地点ID，用于楼栋、楼层、房间等层级结构',
  address_detail VARCHAR(255) DEFAULT NULL COMMENT '地点详细描述，便于用户准确定位',
  longitude DECIMAL(10,7) DEFAULT NULL COMMENT '经度坐标，用于地图展示',
  latitude DECIMAL(10,7) DEFAULT NULL COMMENT '纬度坐标，用于地图展示',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '地点状态：0停用，1启用',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_campus_location_name_parent_deleted (location_name, parent_id, is_deleted),
  KEY idx_campus_location_college_id (college_id),
  KEY idx_campus_location_parent_id (parent_id),
  KEY idx_campus_location_type (location_type),
  CONSTRAINT fk_campus_location_college_id FOREIGN KEY (college_id) REFERENCES college (id) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT fk_campus_location_parent_id FOREIGN KEY (parent_id) REFERENCES campus_location (id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='校内地点表，维护失物或拾物发生地点的标准化信息';

CREATE TABLE item_category (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '物品分类主键ID，系统内部唯一标识',
  parent_id BIGINT UNSIGNED DEFAULT NULL COMMENT '父级分类ID，用于构建多级分类',
  category_name VARCHAR(50) NOT NULL COMMENT '分类名称，如证件、电子产品、书籍、钥匙',
  category_code VARCHAR(50) NOT NULL COMMENT '分类编码，如CARD、DIGITAL、BOOK、KEY',
  icon_url VARCHAR(255) DEFAULT NULL COMMENT '分类图标访问地址，用于前端展示',
  sort_order INT NOT NULL DEFAULT 0 COMMENT '排序值，数值越小展示越靠前',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '分类状态：0停用，1启用',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_item_category_code_deleted (category_code, is_deleted),
  UNIQUE KEY uk_item_category_name_parent_deleted (category_name, parent_id, is_deleted),
  KEY idx_item_category_parent_id (parent_id),
  KEY idx_item_category_status (status),
  CONSTRAINT fk_item_category_parent_id FOREIGN KEY (parent_id) REFERENCES item_category (id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='物品分类表，维护失物和拾物的统一分类体系';

CREATE TABLE lost_item (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '失物信息主键ID，系统内部唯一标识',
  publisher_id BIGINT UNSIGNED NOT NULL COMMENT '发布失物信息的用户ID',
  category_id BIGINT UNSIGNED NOT NULL COMMENT '物品分类ID',
  location_id BIGINT UNSIGNED DEFAULT NULL COMMENT '疑似丢失地点ID',
  title VARCHAR(100) NOT NULL COMMENT '失物标题，用于列表展示和检索',
  item_name VARCHAR(100) NOT NULL COMMENT '丢失物品名称，如校园卡、黑色雨伞',
  item_color VARCHAR(30) DEFAULT NULL COMMENT '物品主要颜色，如黑色、蓝色、银色',
  brand VARCHAR(50) DEFAULT NULL COMMENT '物品品牌或显著标识，如Apple、得力',
  lost_time DATETIME NOT NULL COMMENT '物品丢失时间或估计丢失时间',
  detail_description TEXT NOT NULL COMMENT '丢失物品详细描述，包括外观、特征、包装等',
  contact_name VARCHAR(30) NOT NULL COMMENT '联系人姓名，默认可取发布人真实姓名',
  contact_phone VARCHAR(20) NOT NULL COMMENT '联系人手机号，用于拾到者联系',
  reward_amount DECIMAL(10,2) NOT NULL DEFAULT 0.00 COMMENT '酬谢金额，0表示无酬谢',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '失物状态：1寻找中，2已找回，3已关闭，4待审核，5审核不通过',
  view_count INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '浏览次数，用于热度统计',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  KEY idx_lost_item_publisher_id (publisher_id),
  KEY idx_lost_item_category_id (category_id),
  KEY idx_lost_item_location_id (location_id),
  KEY idx_lost_item_lost_time (lost_time),
  KEY idx_lost_item_status_create_time (status, create_time),
  FULLTEXT KEY ft_lost_item_title_name_desc (title, item_name, detail_description),
  CONSTRAINT fk_lost_item_publisher_id FOREIGN KEY (publisher_id) REFERENCES sys_user (id) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_lost_item_category_id FOREIGN KEY (category_id) REFERENCES item_category (id) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_lost_item_location_id FOREIGN KEY (location_id) REFERENCES campus_location (id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='失物发布表，存储用户丢失物品的寻物信息';

CREATE TABLE found_item (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '拾物信息主键ID，系统内部唯一标识',
  publisher_id BIGINT UNSIGNED NOT NULL COMMENT '发布拾物信息的用户ID',
  category_id BIGINT UNSIGNED NOT NULL COMMENT '物品分类ID',
  location_id BIGINT UNSIGNED DEFAULT NULL COMMENT '拾到地点ID',
  title VARCHAR(100) NOT NULL COMMENT '拾物标题，用于列表展示和检索',
  item_name VARCHAR(100) NOT NULL COMMENT '拾到物品名称，如校园卡、耳机、钥匙',
  item_color VARCHAR(30) DEFAULT NULL COMMENT '物品主要颜色，如黑色、白色、红色',
  brand VARCHAR(50) DEFAULT NULL COMMENT '物品品牌或显著标识，如小米、Apple',
  found_time DATETIME NOT NULL COMMENT '拾到物品的时间',
  detail_description TEXT NOT NULL COMMENT '拾到物品详细描述，包括外观、特征、拾取环境等',
  storage_location VARCHAR(255) DEFAULT NULL COMMENT '当前保管地点，如保卫处、宿管站、发布人处',
  contact_name VARCHAR(30) NOT NULL COMMENT '联系人姓名，默认可取发布人真实姓名',
  contact_phone VARCHAR(20) NOT NULL COMMENT '联系人手机号，用于失主联系',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '拾物状态：1待认领，2认领审核中，3已归还，4已关闭，5待审核，6审核不通过',
  view_count INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '浏览次数，用于热度统计',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  KEY idx_found_item_publisher_id (publisher_id),
  KEY idx_found_item_category_id (category_id),
  KEY idx_found_item_location_id (location_id),
  KEY idx_found_item_found_time (found_time),
  KEY idx_found_item_status_create_time (status, create_time),
  FULLTEXT KEY ft_found_item_title_name_desc (title, item_name, detail_description),
  CONSTRAINT fk_found_item_publisher_id FOREIGN KEY (publisher_id) REFERENCES sys_user (id) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_found_item_category_id FOREIGN KEY (category_id) REFERENCES item_category (id) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_found_item_location_id FOREIGN KEY (location_id) REFERENCES campus_location (id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='拾物发布表，存储用户拾到物品的招领信息';

CREATE TABLE item_image (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '物品图片主键ID，系统内部唯一标识',
  business_type TINYINT NOT NULL COMMENT '图片所属业务类型：1失物信息，2拾物信息',
  business_id BIGINT UNSIGNED NOT NULL COMMENT '图片所属业务记录ID，当business_type为1关联lost_item.id，为2关联found_item.id',
  image_url VARCHAR(255) NOT NULL COMMENT '图片访问地址，用于前端展示',
  image_name VARCHAR(100) DEFAULT NULL COMMENT '图片原始文件名或展示名称',
  image_size INT UNSIGNED DEFAULT NULL COMMENT '图片文件大小，单位字节',
  sort_order INT NOT NULL DEFAULT 0 COMMENT '图片排序值，数值越小展示越靠前',
  is_cover TINYINT NOT NULL DEFAULT 0 COMMENT '是否封面图：0否，1是',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  KEY idx_item_image_business (business_type, business_id),
  KEY idx_item_image_cover (business_type, business_id, is_cover)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='物品图片表，统一存储失物和拾物相关图片';

CREATE TABLE claim_application (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '认领申请主键ID，系统内部唯一标识',
  found_item_id BIGINT UNSIGNED NOT NULL COMMENT '被认领的拾物信息ID',
  applicant_id BIGINT UNSIGNED NOT NULL COMMENT '申请认领的用户ID',
  handler_id BIGINT UNSIGNED DEFAULT NULL COMMENT '处理认领申请的发布人或管理员用户ID',
  claim_reason TEXT NOT NULL COMMENT '认领理由，描述为什么该物品属于申请人',
  proof_description TEXT DEFAULT NULL COMMENT '证明信息，如物品细节、照片、证件后四位等',
  contact_phone VARCHAR(20) NOT NULL COMMENT '申请人联系电话，便于发布人核实',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '申请状态：1待审核，2通过，3驳回，4取消，5已完成交接',
  handle_remark VARCHAR(255) DEFAULT NULL COMMENT '审核处理备注，记录通过或驳回原因',
  handle_time DATETIME DEFAULT NULL COMMENT '审核处理时间',
  return_time DATETIME DEFAULT NULL COMMENT '物品实际归还时间',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_claim_found_applicant_deleted (found_item_id, applicant_id, is_deleted),
  KEY idx_claim_application_found_item_id (found_item_id),
  KEY idx_claim_application_applicant_id (applicant_id),
  KEY idx_claim_application_handler_id (handler_id),
  KEY idx_claim_application_status (status),
  CONSTRAINT fk_claim_application_found_item_id FOREIGN KEY (found_item_id) REFERENCES found_item (id) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_claim_application_applicant_id FOREIGN KEY (applicant_id) REFERENCES sys_user (id) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_claim_application_handler_id FOREIGN KEY (handler_id) REFERENCES sys_user (id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='认领申请表，记录失主对拾物信息发起的认领流程';

CREATE TABLE message_notice (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '消息通知主键ID，系统内部唯一标识',
  receiver_id BIGINT UNSIGNED NOT NULL COMMENT '消息接收用户ID',
  sender_id BIGINT UNSIGNED DEFAULT NULL COMMENT '消息发送用户ID，系统消息可为空',
  notice_type TINYINT NOT NULL COMMENT '通知类型：1系统公告，2认领申请，3审核结果，4评论回复，5平台提醒',
  title VARCHAR(100) NOT NULL COMMENT '通知标题，用于消息列表展示',
  content VARCHAR(500) NOT NULL COMMENT '通知内容摘要或正文',
  related_type TINYINT DEFAULT NULL COMMENT '关联业务类型：1失物信息，2拾物信息，3认领申请，4评论',
  related_id BIGINT UNSIGNED DEFAULT NULL COMMENT '关联业务记录ID，与related_type配合使用',
  read_status TINYINT NOT NULL DEFAULT 0 COMMENT '阅读状态：0未读，1已读',
  read_time DATETIME DEFAULT NULL COMMENT '用户阅读消息的时间',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  KEY idx_message_notice_receiver_read (receiver_id, read_status),
  KEY idx_message_notice_sender_id (sender_id),
  KEY idx_message_notice_type (notice_type),
  KEY idx_message_notice_related (related_type, related_id),
  CONSTRAINT fk_message_notice_receiver_id FOREIGN KEY (receiver_id) REFERENCES sys_user (id) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_message_notice_sender_id FOREIGN KEY (sender_id) REFERENCES sys_user (id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='消息通知表，存储系统提醒、认领申请和评论回复等站内消息';

CREATE TABLE item_comment (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '评论主键ID，系统内部唯一标识',
  user_id BIGINT UNSIGNED NOT NULL COMMENT '发表评论的用户ID',
  parent_id BIGINT UNSIGNED DEFAULT NULL COMMENT '父级评论ID，用于评论回复，一级评论为空',
  business_type TINYINT NOT NULL COMMENT '评论所属业务类型：1失物信息，2拾物信息',
  business_id BIGINT UNSIGNED NOT NULL COMMENT '评论所属业务记录ID，当business_type为1关联lost_item.id，为2关联found_item.id',
  content VARCHAR(500) NOT NULL COMMENT '评论内容，用于线索补充、沟通提醒或信息纠错',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '评论状态：0隐藏，1正常，2待审核，3审核不通过',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  KEY idx_item_comment_user_id (user_id),
  KEY idx_item_comment_parent_id (parent_id),
  KEY idx_item_comment_business (business_type, business_id),
  KEY idx_item_comment_status (status),
  CONSTRAINT fk_item_comment_user_id FOREIGN KEY (user_id) REFERENCES sys_user (id) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_item_comment_parent_id FOREIGN KEY (parent_id) REFERENCES item_comment (id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='物品评论表，存储失物和拾物信息下的用户留言与回复';

CREATE TABLE user_favorite (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '收藏主键ID，系统内部唯一标识',
  user_id BIGINT UNSIGNED NOT NULL COMMENT '收藏用户ID',
  business_type TINYINT NOT NULL COMMENT '收藏业务类型：1失物信息，2拾物信息',
  business_id BIGINT UNSIGNED NOT NULL COMMENT '收藏业务记录ID，当business_type为1关联lost_item.id，为2关联found_item.id',
  favorite_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '收藏时间',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_user_favorite_business_deleted (user_id, business_type, business_id, is_deleted),
  KEY idx_user_favorite_user_id (user_id),
  KEY idx_user_favorite_business (business_type, business_id),
  CONSTRAINT fk_user_favorite_user_id FOREIGN KEY (user_id) REFERENCES sys_user (id) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='用户收藏表，记录用户收藏的失物或拾物信息';

INSERT INTO college (
  college_code,
  college_name,
  contact_phone,
  sort_order,
  status,
  create_time,
  update_time,
  is_deleted
) VALUES
('CS', '计算机学院', '010-10000001', 1, 1, NOW(), NOW(), 0),
('MATH', '数学学院', '010-10000002', 2, 1, NOW(), NOW(), 0),
('FL', '外国语学院', '010-10000003', 3, 1, NOW(), NOW(), 0);

INSERT INTO item_category (
  parent_id,
  category_name,
  category_code,
  icon_url,
  sort_order,
  status,
  create_time,
  update_time,
  is_deleted
) VALUES
(NULL, '证件卡类', 'CARD', NULL, 1, 1, NOW(), NOW(), 0),
(NULL, '电子产品', 'DIGITAL', NULL, 2, 1, NOW(), NOW(), 0),
(NULL, '书籍资料', 'BOOK', NULL, 3, 1, NOW(), NOW(), 0),
(NULL, '生活用品', 'DAILY', NULL, 4, 1, NOW(), NOW(), 0),
(NULL, '钥匙门禁', 'KEY', NULL, 5, 1, NOW(), NOW(), 0),
(NULL, '其他物品', 'OTHER', NULL, 99, 1, NOW(), NOW(), 0);

INSERT INTO campus_location (
  college_id,
  location_name,
  location_type,
  parent_id,
  address_detail,
  longitude,
  latitude,
  status,
  create_time,
  update_time,
  is_deleted
) VALUES
(NULL, '图书馆', 4, NULL, '学校中心区域图书馆主楼', 116.3971280, 39.9165270, 1, NOW(), NOW(), 0),
(NULL, '第一食堂', 3, NULL, '学生生活区第一食堂', 116.3981280, 39.9175270, 1, NOW(), NOW(), 0),
(NULL, '操场', 5, NULL, '东区标准运动场', 116.3991280, 39.9185270, 1, NOW(), NOW(), 0),
(1, '计算机学院楼', 1, NULL, '计算机学院教学与实验楼', 116.4001280, 39.9195270, 1, NOW(), NOW(), 0);
