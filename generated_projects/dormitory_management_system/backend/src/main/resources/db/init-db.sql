SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

CREATE DATABASE IF NOT EXISTS dormitory_management
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_general_ci;

USE dormitory_management;

DROP TABLE IF EXISTS notice;
DROP TABLE IF EXISTS fee_bill;
DROP TABLE IF EXISTS visitor_record;
DROP TABLE IF EXISTS repair_order;
DROP TABLE IF EXISTS accommodation_record;
DROP TABLE IF EXISTS dorm_bed;
DROP TABLE IF EXISTS dorm_room;
DROP TABLE IF EXISTS dorm_building;
DROP TABLE IF EXISTS student;
DROP TABLE IF EXISTS sys_user_role;
DROP TABLE IF EXISTS sys_role;
DROP TABLE IF EXISTS sys_user;

SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE sys_user (
  id BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID，系统用户唯一标识',
  username VARCHAR(50) NOT NULL COMMENT '登录账号，系统内唯一，用于管理员、宿管、学生登录',
  password VARCHAR(100) NOT NULL COMMENT '登录密码，存储BCrypt等加密后的密码摘要，禁止存储明文',
  real_name VARCHAR(50) NOT NULL COMMENT '用户真实姓名，用于页面展示和业务审计',
  phone VARCHAR(20) DEFAULT NULL COMMENT '手机号码，用于联系用户和找回账号',
  email VARCHAR(100) DEFAULT NULL COMMENT '邮箱地址，用于通知或账号扩展功能',
  user_type TINYINT NOT NULL DEFAULT 1 COMMENT '用户类型：1管理员，2宿管，3学生',
  related_student_id BIGINT DEFAULT NULL COMMENT '关联学生ID，当用户类型为学生时关联student表主键',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '账号状态：0禁用，1启用',
  last_login_time DATETIME DEFAULT NULL COMMENT '最近一次登录时间，用于安全审计',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录数据首次入库时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录数据最后一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_sys_user_username_deleted (username, is_deleted),
  UNIQUE KEY uk_sys_user_phone_deleted (phone, is_deleted),
  KEY idx_sys_user_related_student_id (related_student_id),
  KEY idx_sys_user_status (status),
  CONSTRAINT chk_sys_user_user_type CHECK (user_type IN (1, 2, 3)),
  CONSTRAINT chk_sys_user_status CHECK (status IN (0, 1)),
  CONSTRAINT chk_sys_user_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='系统用户表，存储管理员、宿管、学生等登录账号信息';

CREATE TABLE sys_role (
  id BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID，角色唯一标识',
  role_code VARCHAR(50) NOT NULL COMMENT '角色编码，例如ADMIN、DORM_MANAGER、STUDENT，用于后端权限判断',
  role_name VARCHAR(50) NOT NULL COMMENT '角色名称，例如系统管理员、宿舍管理员、学生',
  description VARCHAR(200) DEFAULT NULL COMMENT '角色说明，描述该角色的权限范围和业务职责',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '角色状态：0禁用，1启用',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录数据首次入库时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录数据最后一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_sys_role_code_deleted (role_code, is_deleted),
  KEY idx_sys_role_status (status),
  CONSTRAINT chk_sys_role_status CHECK (status IN (0, 1)),
  CONSTRAINT chk_sys_role_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='系统角色表，存储系统登录用户的角色定义';

CREATE TABLE sys_user_role (
  id BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID，用户角色关系唯一标识',
  user_id BIGINT NOT NULL COMMENT '用户ID，关联sys_user表主键',
  role_id BIGINT NOT NULL COMMENT '角色ID，关联sys_role表主键',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录用户授予角色的时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录用户角色关系最后一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_sys_user_role_user_role_deleted (user_id, role_id, is_deleted),
  KEY idx_sys_user_role_user_id (user_id),
  KEY idx_sys_user_role_role_id (role_id),
  CONSTRAINT fk_sys_user_role_user FOREIGN KEY (user_id) REFERENCES sys_user (id),
  CONSTRAINT fk_sys_user_role_role FOREIGN KEY (role_id) REFERENCES sys_role (id),
  CONSTRAINT chk_sys_user_role_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='用户角色关联表，用于实现一个用户拥有多个角色';

CREATE TABLE student (
  id BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID，学生唯一标识',
  student_no VARCHAR(30) NOT NULL COMMENT '学号，学校范围内唯一，是学生业务身份标识',
  name VARCHAR(50) NOT NULL COMMENT '学生姓名',
  gender TINYINT NOT NULL COMMENT '性别：1男，2女，0未知',
  id_card_no VARCHAR(30) DEFAULT NULL COMMENT '身份证号，用于实名登记，业务中应脱敏展示',
  phone VARCHAR(20) NOT NULL COMMENT '学生联系电话',
  college VARCHAR(100) NOT NULL COMMENT '学院名称，例如计算机学院',
  major VARCHAR(100) NOT NULL COMMENT '专业名称，例如软件工程',
  class_name VARCHAR(100) NOT NULL COMMENT '班级名称，例如软工2201',
  grade_year SMALLINT NOT NULL COMMENT '入学年份，例如2022',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '学生状态：0离校，1在读，2休学，3毕业',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录数据首次入库时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录数据最后一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_student_no_deleted (student_no, is_deleted),
  UNIQUE KEY uk_student_phone_deleted (phone, is_deleted),
  KEY idx_student_college_major_class (college, major, class_name),
  KEY idx_student_status (status),
  CONSTRAINT chk_student_gender CHECK (gender IN (0, 1, 2)),
  CONSTRAINT chk_student_status CHECK (status IN (0, 1, 2, 3)),
  CONSTRAINT chk_student_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='学生信息表，存储住宿学生的基础学籍信息';

ALTER TABLE sys_user
  ADD CONSTRAINT fk_sys_user_student FOREIGN KEY (related_student_id) REFERENCES student (id);

CREATE TABLE dorm_building (
  id BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID，宿舍楼唯一标识',
  building_no VARCHAR(30) NOT NULL COMMENT '宿舍楼编号，例如A01、B02，系统内唯一',
  building_name VARCHAR(100) NOT NULL COMMENT '宿舍楼名称，例如一号男生公寓',
  gender_type TINYINT NOT NULL COMMENT '住宿性别类型：1男生宿舍，2女生宿舍，3混合宿舍',
  floor_count SMALLINT NOT NULL COMMENT '楼层总数',
  address VARCHAR(200) DEFAULT NULL COMMENT '宿舍楼详细地址或校区位置描述',
  manager_user_id BIGINT DEFAULT NULL COMMENT '负责宿管用户ID，关联sys_user表主键',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '宿舍楼状态：0停用，1启用，2维修中',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录数据首次入库时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录数据最后一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_dorm_building_no_deleted (building_no, is_deleted),
  KEY idx_dorm_building_manager_user_id (manager_user_id),
  KEY idx_dorm_building_status (status),
  CONSTRAINT fk_dorm_building_manager_user FOREIGN KEY (manager_user_id) REFERENCES sys_user (id),
  CONSTRAINT chk_dorm_building_gender_type CHECK (gender_type IN (1, 2, 3)),
  CONSTRAINT chk_dorm_building_status CHECK (status IN (0, 1, 2)),
  CONSTRAINT chk_dorm_building_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='宿舍楼表，存储宿舍楼基础信息和负责宿管';

CREATE TABLE dorm_room (
  id BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID，宿舍房间唯一标识',
  building_id BIGINT NOT NULL COMMENT '所属宿舍楼ID，关联dorm_building表主键',
  room_no VARCHAR(30) NOT NULL COMMENT '房间号，例如101、602',
  floor_no SMALLINT NOT NULL COMMENT '所在楼层',
  room_type TINYINT NOT NULL COMMENT '房间类型：1四人间，2六人间，3八人间，4其他',
  capacity SMALLINT NOT NULL COMMENT '房间床位容量，表示该房间最多可住人数',
  occupied_count SMALLINT NOT NULL DEFAULT 0 COMMENT '已入住人数，便于快速统计，实际以床位入住记录为准',
  monthly_fee DECIMAL(10,2) NOT NULL DEFAULT 0.00 COMMENT '月住宿费标准，单位元',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '房间状态：0停用，1可用，2已满，3维修中',
  remark VARCHAR(200) DEFAULT NULL COMMENT '房间备注，例如朝向、设施说明等',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录数据首次入库时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录数据最后一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_dorm_room_building_room_deleted (building_id, room_no, is_deleted),
  KEY idx_dorm_room_building_id (building_id),
  KEY idx_dorm_room_status (status),
  CONSTRAINT fk_dorm_room_building FOREIGN KEY (building_id) REFERENCES dorm_building (id),
  CONSTRAINT chk_dorm_room_room_type CHECK (room_type IN (1, 2, 3, 4)),
  CONSTRAINT chk_dorm_room_status CHECK (status IN (0, 1, 2, 3)),
  CONSTRAINT chk_dorm_room_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='宿舍房间表，存储每栋宿舍楼下的房间信息';

CREATE TABLE dorm_bed (
  id BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID，床位唯一标识',
  room_id BIGINT NOT NULL COMMENT '所属房间ID，关联dorm_room表主键',
  bed_no VARCHAR(30) NOT NULL COMMENT '床位号，例如1号床、A床、上铺1',
  status TINYINT NOT NULL DEFAULT 0 COMMENT '床位状态：0空闲，1已入住，2维修中，3停用',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录数据首次入库时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录数据最后一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_dorm_bed_room_bed_deleted (room_id, bed_no, is_deleted),
  KEY idx_dorm_bed_room_id (room_id),
  KEY idx_dorm_bed_status (status),
  CONSTRAINT fk_dorm_bed_room FOREIGN KEY (room_id) REFERENCES dorm_room (id),
  CONSTRAINT chk_dorm_bed_status CHECK (status IN (0, 1, 2, 3)),
  CONSTRAINT chk_dorm_bed_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='宿舍床位表，存储房间内具体床位信息';

CREATE TABLE accommodation_record (
  id BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID，住宿记录唯一标识',
  student_id BIGINT NOT NULL COMMENT '学生ID，关联student表主键',
  building_id BIGINT NOT NULL COMMENT '宿舍楼ID，冗余保存便于查询，关联dorm_building表主键',
  room_id BIGINT NOT NULL COMMENT '房间ID，关联dorm_room表主键',
  bed_id BIGINT NOT NULL COMMENT '床位ID，关联dorm_bed表主键',
  check_in_date DATE NOT NULL COMMENT '入住日期',
  check_out_date DATE DEFAULT NULL COMMENT '退宿日期，当前在住时为空',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '住宿状态：1在住，2已退宿，3调宿中',
  operator_user_id BIGINT DEFAULT NULL COMMENT '办理人员用户ID，关联sys_user表主键',
  remark VARCHAR(300) DEFAULT NULL COMMENT '住宿记录备注，例如调宿原因、特殊说明',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录数据首次入库时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录数据最后一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  KEY idx_accommodation_student_id (student_id),
  KEY idx_accommodation_building_id (building_id),
  KEY idx_accommodation_room_id (room_id),
  KEY idx_accommodation_bed_id (bed_id),
  KEY idx_accommodation_status (status),
  KEY idx_accommodation_operator_user_id (operator_user_id),
  CONSTRAINT fk_accommodation_student FOREIGN KEY (student_id) REFERENCES student (id),
  CONSTRAINT fk_accommodation_building FOREIGN KEY (building_id) REFERENCES dorm_building (id),
  CONSTRAINT fk_accommodation_room FOREIGN KEY (room_id) REFERENCES dorm_room (id),
  CONSTRAINT fk_accommodation_bed FOREIGN KEY (bed_id) REFERENCES dorm_bed (id),
  CONSTRAINT fk_accommodation_operator_user FOREIGN KEY (operator_user_id) REFERENCES sys_user (id),
  CONSTRAINT chk_accommodation_status CHECK (status IN (1, 2, 3)),
  CONSTRAINT chk_accommodation_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='住宿记录表，记录学生入住、退宿和调宿历史';

CREATE TABLE repair_order (
  id BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID，报修工单唯一标识',
  order_no VARCHAR(40) NOT NULL COMMENT '报修单号，系统生成，业务唯一',
  student_id BIGINT DEFAULT NULL COMMENT '报修学生ID，关联student表主键，宿管代报时也可为空',
  building_id BIGINT NOT NULL COMMENT '报修所属宿舍楼ID，关联dorm_building表主键',
  room_id BIGINT NOT NULL COMMENT '报修所属房间ID，关联dorm_room表主键',
  repair_type TINYINT NOT NULL COMMENT '报修类型：1水电，2门窗，3家具，4网络，5其他',
  title VARCHAR(100) NOT NULL COMMENT '报修标题，简要描述问题',
  content VARCHAR(500) NOT NULL COMMENT '报修详细内容，说明故障现象和位置',
  contact_name VARCHAR(50) NOT NULL COMMENT '联系人姓名',
  contact_phone VARCHAR(20) NOT NULL COMMENT '联系人电话',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '工单状态：1待受理，2处理中，3已完成，4已取消',
  handler_user_id BIGINT DEFAULT NULL COMMENT '处理人员用户ID，关联sys_user表主键',
  handle_result VARCHAR(500) DEFAULT NULL COMMENT '处理结果说明，完成维修时填写',
  finish_time DATETIME DEFAULT NULL COMMENT '维修完成时间',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录报修提交时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录工单最后一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_repair_order_no_deleted (order_no, is_deleted),
  KEY idx_repair_order_student_id (student_id),
  KEY idx_repair_order_building_id (building_id),
  KEY idx_repair_order_room_id (room_id),
  KEY idx_repair_order_handler_user_id (handler_user_id),
  KEY idx_repair_order_status (status),
  CONSTRAINT fk_repair_order_student FOREIGN KEY (student_id) REFERENCES student (id),
  CONSTRAINT fk_repair_order_building FOREIGN KEY (building_id) REFERENCES dorm_building (id),
  CONSTRAINT fk_repair_order_room FOREIGN KEY (room_id) REFERENCES dorm_room (id),
  CONSTRAINT fk_repair_order_handler_user FOREIGN KEY (handler_user_id) REFERENCES sys_user (id),
  CONSTRAINT chk_repair_order_repair_type CHECK (repair_type IN (1, 2, 3, 4, 5)),
  CONSTRAINT chk_repair_order_status CHECK (status IN (1, 2, 3, 4)),
  CONSTRAINT chk_repair_order_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='报修工单表，记录宿舍设施报修、处理和完成情况';

CREATE TABLE visitor_record (
  id BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID，访客登记记录唯一标识',
  visitor_name VARCHAR(50) NOT NULL COMMENT '访客姓名',
  visitor_phone VARCHAR(20) NOT NULL COMMENT '访客联系电话',
  visitor_id_card_no VARCHAR(30) DEFAULT NULL COMMENT '访客身份证号，用于门禁实名登记，展示时应脱敏',
  student_id BIGINT DEFAULT NULL COMMENT '被访学生ID，关联student表主键',
  building_id BIGINT NOT NULL COMMENT '访问宿舍楼ID，关联dorm_building表主键',
  visit_reason VARCHAR(200) NOT NULL COMMENT '访问事由，例如探亲、送物品、维修协助',
  enter_time DATETIME NOT NULL COMMENT '进入时间',
  leave_time DATETIME DEFAULT NULL COMMENT '离开时间，未离开时为空',
  register_user_id BIGINT DEFAULT NULL COMMENT '登记人员用户ID，关联sys_user表主键',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '访问状态：1已进入，2已离开，3拒绝进入',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录访客登记时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录访客记录最后一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  KEY idx_visitor_student_id (student_id),
  KEY idx_visitor_building_id (building_id),
  KEY idx_visitor_register_user_id (register_user_id),
  KEY idx_visitor_enter_time (enter_time),
  KEY idx_visitor_status (status),
  CONSTRAINT fk_visitor_student FOREIGN KEY (student_id) REFERENCES student (id),
  CONSTRAINT fk_visitor_building FOREIGN KEY (building_id) REFERENCES dorm_building (id),
  CONSTRAINT fk_visitor_register_user FOREIGN KEY (register_user_id) REFERENCES sys_user (id),
  CONSTRAINT chk_visitor_status CHECK (status IN (1, 2, 3)),
  CONSTRAINT chk_visitor_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='访客登记表，记录外来人员进出宿舍楼情况';

CREATE TABLE fee_bill (
  id BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID，费用账单唯一标识',
  bill_no VARCHAR(40) NOT NULL COMMENT '账单编号，系统生成，业务唯一',
  student_id BIGINT NOT NULL COMMENT '缴费学生ID，关联student表主键',
  room_id BIGINT DEFAULT NULL COMMENT '关联房间ID，关联dorm_room表主键，用于住宿费、水电费等账单归属',
  fee_type TINYINT NOT NULL COMMENT '费用类型：1住宿费，2水费，3电费，4赔偿费，5其他',
  bill_period VARCHAR(20) NOT NULL COMMENT '账单周期，例如2024-09或2024学年第一学期',
  amount DECIMAL(10,2) NOT NULL COMMENT '应缴金额，单位元',
  paid_amount DECIMAL(10,2) NOT NULL DEFAULT 0.00 COMMENT '已缴金额，单位元',
  due_date DATE NOT NULL COMMENT '缴费截止日期',
  pay_time DATETIME DEFAULT NULL COMMENT '缴费完成时间，未支付时为空',
  pay_method TINYINT DEFAULT NULL COMMENT '支付方式：1现金，2支付宝，3微信，4银行卡，5其他',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '账单状态：1待缴费，2部分缴费，3已缴费，4已逾期，5已取消',
  remark VARCHAR(300) DEFAULT NULL COMMENT '账单备注，例如费用说明或减免原因',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录账单生成时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录账单最后一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  UNIQUE KEY uk_fee_bill_no_deleted (bill_no, is_deleted),
  KEY idx_fee_bill_student_id (student_id),
  KEY idx_fee_bill_room_id (room_id),
  KEY idx_fee_bill_status (status),
  KEY idx_fee_bill_due_date (due_date),
  CONSTRAINT fk_fee_bill_student FOREIGN KEY (student_id) REFERENCES student (id),
  CONSTRAINT fk_fee_bill_room FOREIGN KEY (room_id) REFERENCES dorm_room (id),
  CONSTRAINT chk_fee_bill_fee_type CHECK (fee_type IN (1, 2, 3, 4, 5)),
  CONSTRAINT chk_fee_bill_pay_method CHECK (pay_method IS NULL OR pay_method IN (1, 2, 3, 4, 5)),
  CONSTRAINT chk_fee_bill_status CHECK (status IN (1, 2, 3, 4, 5)),
  CONSTRAINT chk_fee_bill_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='费用账单表，记录学生住宿费、水电费等缴费信息';

CREATE TABLE notice (
  id BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID，公告唯一标识',
  title VARCHAR(150) NOT NULL COMMENT '公告标题',
  content TEXT NOT NULL COMMENT '公告内容，支持存储较长文本',
  notice_type TINYINT NOT NULL DEFAULT 1 COMMENT '公告类型：1普通通知，2安全提醒，3缴费通知，4维修通知',
  target_type TINYINT NOT NULL DEFAULT 1 COMMENT '发布范围：1全部用户，2指定宿舍楼，3学生，4宿管',
  target_building_id BIGINT DEFAULT NULL COMMENT '目标宿舍楼ID，当发布范围为指定宿舍楼时关联dorm_building表主键',
  publisher_user_id BIGINT NOT NULL COMMENT '发布人用户ID，关联sys_user表主键',
  publish_time DATETIME DEFAULT NULL COMMENT '发布时间，未发布时为空',
  status TINYINT NOT NULL DEFAULT 0 COMMENT '公告状态：0草稿，1已发布，2已撤回',
  create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录公告创建时间',
  update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录公告最后一次修改时间',
  is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (id),
  KEY idx_notice_target_building_id (target_building_id),
  KEY idx_notice_publisher_user_id (publisher_user_id),
  KEY idx_notice_status_publish_time (status, publish_time),
  CONSTRAINT fk_notice_target_building FOREIGN KEY (target_building_id) REFERENCES dorm_building (id),
  CONSTRAINT fk_notice_publisher_user FOREIGN KEY (publisher_user_id) REFERENCES sys_user (id),
  CONSTRAINT chk_notice_notice_type CHECK (notice_type IN (1, 2, 3, 4)),
  CONSTRAINT chk_notice_target_type CHECK (target_type IN (1, 2, 3, 4)),
  CONSTRAINT chk_notice_status CHECK (status IN (0, 1, 2)),
  CONSTRAINT chk_notice_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='公告通知表，记录宿舍管理系统发布的通知公告';

INSERT INTO sys_role (role_code, role_name, description, status) VALUES
('ADMIN', '系统管理员', '拥有系统用户、宿舍资源、学生信息、公告和统计等全部管理权限', 1),
('DORM_MANAGER', '宿舍管理员', '负责宿舍楼、房间、床位、访客、报修等日常宿舍管理工作', 1),
('STUDENT', '学生', '可查看本人住宿信息、提交报修、查看公告和费用账单', 1);

INSERT INTO sys_user (username, password, real_name, phone, email, user_type, related_student_id, status) VALUES
('admin', '$2a$10$7EqJtq98hPqEX7fNZaFWoOhi0x2x4x2x4x2x4x2x4x2x4x2x4x2x4', '系统管理员', '13800000000', 'admin@example.com', 1, NULL, 1);

INSERT INTO sys_user_role (user_id, role_id) VALUES
(1, 1);
