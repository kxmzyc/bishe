SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS prescription_item;
DROP TABLE IF EXISTS prescription;
DROP TABLE IF EXISTS medicine;
DROP TABLE IF EXISTS medical_record;
DROP TABLE IF EXISTS appointment;
DROP TABLE IF EXISTS schedule_slot;
DROP TABLE IF EXISTS doctor_schedule;
DROP TABLE IF EXISTS doctor;
DROP TABLE IF EXISTS department;
DROP TABLE IF EXISTS patient;
DROP TABLE IF EXISTS sys_user;

SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE sys_user (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '用户主键ID',
    username VARCHAR(50) NOT NULL COMMENT '登录用户名，全系统唯一',
    password VARCHAR(100) NOT NULL COMMENT '登录密码密文，建议后端使用BCrypt加密存储',
    real_name VARCHAR(50) NOT NULL COMMENT '用户真实姓名，用于页面展示和业务识别',
    phone VARCHAR(20) NOT NULL COMMENT '手机号码，用于登录、找回密码和预约通知',
    email VARCHAR(100) DEFAULT NULL COMMENT '电子邮箱，用于接收系统通知，可为空',
    avatar_url VARCHAR(255) DEFAULT NULL COMMENT '用户头像访问地址，可为空',
    role_type TINYINT NOT NULL COMMENT '用户角色类型：1管理员，2医生，3患者',
    gender TINYINT DEFAULT 0 COMMENT '性别：0未知，1男，2女',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '账号状态：0禁用，1正常',
    last_login_time DATETIME DEFAULT NULL COMMENT '最近一次登录时间',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_sys_user_username (username),
    UNIQUE KEY uk_sys_user_phone (phone),
    KEY idx_sys_user_role_type (role_type),
    KEY idx_sys_user_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='系统用户表，存储管理员、医生、患者的统一登录账号信息';

CREATE TABLE patient (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '患者主键ID',
    user_id BIGINT UNSIGNED NOT NULL COMMENT '关联系统用户ID，一个患者对应一个登录账号',
    patient_no VARCHAR(32) NOT NULL COMMENT '患者编号，全系统唯一，用于业务展示和检索',
    name VARCHAR(50) NOT NULL COMMENT '患者姓名',
    gender TINYINT NOT NULL DEFAULT 0 COMMENT '患者性别：0未知，1男，2女',
    birth_date DATE DEFAULT NULL COMMENT '出生日期，用于计算年龄',
    id_card VARCHAR(18) NOT NULL COMMENT '身份证号码，实名认证使用',
    phone VARCHAR(20) NOT NULL COMMENT '患者联系电话',
    address VARCHAR(255) DEFAULT NULL COMMENT '患者联系地址',
    emergency_contact VARCHAR(50) DEFAULT NULL COMMENT '紧急联系人姓名',
    emergency_phone VARCHAR(20) DEFAULT NULL COMMENT '紧急联系人电话',
    allergy_history VARCHAR(500) DEFAULT NULL COMMENT '过敏史说明，如青霉素过敏等',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_patient_user_id (user_id),
    UNIQUE KEY uk_patient_patient_no (patient_no),
    UNIQUE KEY uk_patient_id_card (id_card),
    KEY idx_patient_phone (phone),
    CONSTRAINT fk_patient_user_id FOREIGN KEY (user_id) REFERENCES sys_user (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='患者档案表，存储患者实名认证和基础健康档案信息';

CREATE TABLE department (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '科室主键ID',
    parent_id BIGINT UNSIGNED DEFAULT NULL COMMENT '上级科室ID，NULL表示一级科室',
    dept_code VARCHAR(32) NOT NULL COMMENT '科室编码，全系统唯一',
    dept_name VARCHAR(100) NOT NULL COMMENT '科室名称，如内科、外科、儿科',
    dept_level TINYINT NOT NULL DEFAULT 1 COMMENT '科室层级：1一级科室，2二级科室',
    location VARCHAR(100) DEFAULT NULL COMMENT '科室所在位置，如门诊楼3层A区',
    telephone VARCHAR(30) DEFAULT NULL COMMENT '科室联系电话',
    sort_order INT NOT NULL DEFAULT 0 COMMENT '排序号，数值越小越靠前',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '科室状态：0停用，1启用',
    description VARCHAR(500) DEFAULT NULL COMMENT '科室简介，用于前台展示',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_department_dept_code (dept_code),
    KEY idx_department_parent_id (parent_id),
    KEY idx_department_status (status),
    CONSTRAINT fk_department_parent_id FOREIGN KEY (parent_id) REFERENCES department (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='医院科室表，维护医院科室层级和基础信息';

CREATE TABLE doctor (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '医生主键ID',
    user_id BIGINT UNSIGNED NOT NULL COMMENT '关联系统用户ID，一个医生对应一个登录账号',
    department_id BIGINT UNSIGNED NOT NULL COMMENT '所属科室ID',
    doctor_no VARCHAR(32) NOT NULL COMMENT '医生工号，全系统唯一',
    name VARCHAR(50) NOT NULL COMMENT '医生姓名',
    gender TINYINT NOT NULL DEFAULT 0 COMMENT '医生性别：0未知，1男，2女',
    title VARCHAR(50) NOT NULL COMMENT '医生职称，如主任医师、副主任医师、主治医师',
    specialty VARCHAR(255) DEFAULT NULL COMMENT '医生擅长方向，如高血压、糖尿病、呼吸系统疾病',
    introduction VARCHAR(1000) DEFAULT NULL COMMENT '医生个人简介，用于患者预约时查看',
    consultation_fee DECIMAL(10,2) NOT NULL DEFAULT 0.00 COMMENT '挂号咨询费用，单位元',
    working_years SMALLINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '从业年限',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '医生状态：0停诊，1正常出诊',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_doctor_user_id (user_id),
    UNIQUE KEY uk_doctor_doctor_no (doctor_no),
    KEY idx_doctor_department_id (department_id),
    KEY idx_doctor_status (status),
    CONSTRAINT fk_doctor_user_id FOREIGN KEY (user_id) REFERENCES sys_user (id),
    CONSTRAINT fk_doctor_department_id FOREIGN KEY (department_id) REFERENCES department (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='医生信息表，存储医生所属科室、职称、挂号费和出诊状态';

CREATE TABLE doctor_schedule (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '医生排班主键ID',
    doctor_id BIGINT UNSIGNED NOT NULL COMMENT '医生ID',
    department_id BIGINT UNSIGNED NOT NULL COMMENT '排班科室ID，通常与医生所属科室一致',
    work_date DATE NOT NULL COMMENT '出诊日期',
    period_type TINYINT NOT NULL COMMENT '出诊时段类型：1上午，2下午，3晚上',
    start_time TIME NOT NULL COMMENT '出诊开始时间',
    end_time TIME NOT NULL COMMENT '出诊结束时间',
    total_quota INT UNSIGNED NOT NULL COMMENT '本次排班总号源数量',
    remaining_quota INT UNSIGNED NOT NULL COMMENT '本次排班剩余号源数量',
    room_no VARCHAR(50) DEFAULT NULL COMMENT '诊室编号或诊室名称',
    schedule_status TINYINT NOT NULL DEFAULT 1 COMMENT '排班状态：0停诊，1可预约，2已约满',
    remark VARCHAR(255) DEFAULT NULL COMMENT '排班备注，如临时专家门诊、节假日门诊',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_doctor_schedule_doctor_date_period (doctor_id, work_date, period_type),
    KEY idx_doctor_schedule_department_id (department_id),
    KEY idx_doctor_schedule_work_date (work_date),
    KEY idx_doctor_schedule_status (schedule_status),
    CONSTRAINT fk_doctor_schedule_doctor_id FOREIGN KEY (doctor_id) REFERENCES doctor (id),
    CONSTRAINT fk_doctor_schedule_department_id FOREIGN KEY (department_id) REFERENCES department (id),
    CONSTRAINT ck_doctor_schedule_quota CHECK (remaining_quota <= total_quota)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='医生排班表，定义医生在指定日期和时段的出诊计划';

CREATE TABLE schedule_slot (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '号源时段主键ID',
    schedule_id BIGINT UNSIGNED NOT NULL COMMENT '关联医生排班ID',
    slot_no INT UNSIGNED NOT NULL COMMENT '号源序号，用于患者排队叫号',
    start_time TIME NOT NULL COMMENT '号源开始时间',
    end_time TIME NOT NULL COMMENT '号源结束时间',
    quota INT UNSIGNED NOT NULL DEFAULT 1 COMMENT '该时间段可预约人数',
    booked_count INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '该时间段已预约人数',
    slot_status TINYINT NOT NULL DEFAULT 1 COMMENT '号源状态：0停用，1可预约，2已约满',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_schedule_slot_schedule_slot_no (schedule_id, slot_no),
    KEY idx_schedule_slot_schedule_id (schedule_id),
    KEY idx_schedule_slot_status (slot_status),
    CONSTRAINT fk_schedule_slot_schedule_id FOREIGN KEY (schedule_id) REFERENCES doctor_schedule (id),
    CONSTRAINT ck_schedule_slot_quota CHECK (booked_count <= quota)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='排班号源时段表，将医生排班拆分为可预约的具体时间段';

CREATE TABLE appointment (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '预约挂号主键ID',
    appointment_no VARCHAR(32) NOT NULL COMMENT '预约单号，全系统唯一，用于查询和支付对账',
    patient_id BIGINT UNSIGNED NOT NULL COMMENT '患者ID',
    doctor_id BIGINT UNSIGNED NOT NULL COMMENT '医生ID',
    department_id BIGINT UNSIGNED NOT NULL COMMENT '科室ID',
    schedule_id BIGINT UNSIGNED NOT NULL COMMENT '医生排班ID',
    slot_id BIGINT UNSIGNED NOT NULL COMMENT '号源时段ID',
    visit_date DATE NOT NULL COMMENT '就诊日期，冗余自排班日期，便于快速查询',
    visit_start_time TIME NOT NULL COMMENT '预计就诊开始时间，冗余自号源开始时间',
    visit_end_time TIME NOT NULL COMMENT '预计就诊结束时间，冗余自号源结束时间',
    queue_no INT UNSIGNED NOT NULL COMMENT '就诊排队号，通常取号源序号',
    fee_amount DECIMAL(10,2) NOT NULL DEFAULT 0.00 COMMENT '挂号费用金额，单位元',
    pay_status TINYINT NOT NULL DEFAULT 0 COMMENT '支付状态：0未支付，1已支付，2已退款',
    appointment_status TINYINT NOT NULL DEFAULT 1 COMMENT '预约状态：0已取消，1待就诊，2已完成，3爽约',
    cancel_reason VARCHAR(255) DEFAULT NULL COMMENT '取消原因，预约取消时填写',
    cancel_time DATETIME DEFAULT NULL COMMENT '取消时间',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_appointment_no (appointment_no),
    KEY idx_appointment_patient_id (patient_id),
    KEY idx_appointment_doctor_id (doctor_id),
    KEY idx_appointment_department_id (department_id),
    KEY idx_appointment_schedule_id (schedule_id),
    KEY idx_appointment_slot_id (slot_id),
    KEY idx_appointment_visit_date (visit_date),
    KEY idx_appointment_status (appointment_status),
    CONSTRAINT fk_appointment_patient_id FOREIGN KEY (patient_id) REFERENCES patient (id),
    CONSTRAINT fk_appointment_doctor_id FOREIGN KEY (doctor_id) REFERENCES doctor (id),
    CONSTRAINT fk_appointment_department_id FOREIGN KEY (department_id) REFERENCES department (id),
    CONSTRAINT fk_appointment_schedule_id FOREIGN KEY (schedule_id) REFERENCES doctor_schedule (id),
    CONSTRAINT fk_appointment_slot_id FOREIGN KEY (slot_id) REFERENCES schedule_slot (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='预约挂号表，记录患者对医生排班号源的预约信息';

CREATE TABLE medical_record (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '病历主键ID',
    appointment_id BIGINT UNSIGNED NOT NULL COMMENT '关联预约挂号ID，一个已就诊预约通常对应一份病历',
    patient_id BIGINT UNSIGNED NOT NULL COMMENT '患者ID',
    doctor_id BIGINT UNSIGNED NOT NULL COMMENT '接诊医生ID',
    department_id BIGINT UNSIGNED NOT NULL COMMENT '接诊科室ID',
    chief_complaint VARCHAR(500) NOT NULL COMMENT '主诉，记录患者主要症状和持续时间',
    present_illness VARCHAR(1000) DEFAULT NULL COMMENT '现病史，记录本次发病经过',
    past_history VARCHAR(1000) DEFAULT NULL COMMENT '既往史，记录既往疾病、手术、过敏等情况',
    physical_exam VARCHAR(1000) DEFAULT NULL COMMENT '体格检查结果',
    diagnosis VARCHAR(500) NOT NULL COMMENT '诊断结果',
    treatment_advice VARCHAR(1000) DEFAULT NULL COMMENT '处理意见和医嘱',
    visit_time DATETIME NOT NULL COMMENT '实际就诊时间',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_medical_record_appointment_id (appointment_id),
    KEY idx_medical_record_patient_id (patient_id),
    KEY idx_medical_record_doctor_id (doctor_id),
    KEY idx_medical_record_department_id (department_id),
    KEY idx_medical_record_visit_time (visit_time),
    CONSTRAINT fk_medical_record_appointment_id FOREIGN KEY (appointment_id) REFERENCES appointment (id),
    CONSTRAINT fk_medical_record_patient_id FOREIGN KEY (patient_id) REFERENCES patient (id),
    CONSTRAINT fk_medical_record_doctor_id FOREIGN KEY (doctor_id) REFERENCES doctor (id),
    CONSTRAINT fk_medical_record_department_id FOREIGN KEY (department_id) REFERENCES department (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='电子病历表，记录医生接诊后的诊断和处理意见';

CREATE TABLE medicine (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '药品主键ID',
    medicine_code VARCHAR(32) NOT NULL COMMENT '药品编码，全系统唯一',
    medicine_name VARCHAR(100) NOT NULL COMMENT '药品名称',
    specification VARCHAR(100) NOT NULL COMMENT '药品规格，如0.25g*24片/盒',
    dosage_form VARCHAR(50) NOT NULL COMMENT '剂型，如片剂、胶囊、注射液',
    manufacturer VARCHAR(100) DEFAULT NULL COMMENT '生产厂家',
    unit VARCHAR(20) NOT NULL COMMENT '最小销售单位，如盒、瓶、支',
    unit_price DECIMAL(10,2) NOT NULL DEFAULT 0.00 COMMENT '药品单价，单位元',
    stock_quantity INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '当前库存数量',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '药品状态：0下架，1可用',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_medicine_code (medicine_code),
    KEY idx_medicine_name (medicine_name),
    KEY idx_medicine_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='药品字典表，维护处方开药所需的药品基础信息和库存信息';

CREATE TABLE prescription (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '处方主键ID',
    prescription_no VARCHAR(32) NOT NULL COMMENT '处方单号，全系统唯一',
    medical_record_id BIGINT UNSIGNED NOT NULL COMMENT '关联电子病历ID',
    appointment_id BIGINT UNSIGNED NOT NULL COMMENT '关联预约挂号ID',
    patient_id BIGINT UNSIGNED NOT NULL COMMENT '患者ID',
    doctor_id BIGINT UNSIGNED NOT NULL COMMENT '开方医生ID',
    total_amount DECIMAL(10,2) NOT NULL DEFAULT 0.00 COMMENT '处方药品总金额，单位元',
    prescription_status TINYINT NOT NULL DEFAULT 1 COMMENT '处方状态：0作废，1待取药，2已取药',
    remark VARCHAR(500) DEFAULT NULL COMMENT '处方备注，如特殊用药说明',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_prescription_no (prescription_no),
    KEY idx_prescription_medical_record_id (medical_record_id),
    KEY idx_prescription_appointment_id (appointment_id),
    KEY idx_prescription_patient_id (patient_id),
    KEY idx_prescription_doctor_id (doctor_id),
    KEY idx_prescription_status (prescription_status),
    CONSTRAINT fk_prescription_medical_record_id FOREIGN KEY (medical_record_id) REFERENCES medical_record (id),
    CONSTRAINT fk_prescription_appointment_id FOREIGN KEY (appointment_id) REFERENCES appointment (id),
    CONSTRAINT fk_prescription_patient_id FOREIGN KEY (patient_id) REFERENCES patient (id),
    CONSTRAINT fk_prescription_doctor_id FOREIGN KEY (doctor_id) REFERENCES doctor (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='处方主表，记录医生为患者开具处方的汇总信息';

CREATE TABLE prescription_item (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '处方明细主键ID',
    prescription_id BIGINT UNSIGNED NOT NULL COMMENT '处方主表ID',
    medicine_id BIGINT UNSIGNED NOT NULL COMMENT '药品ID',
    medicine_name VARCHAR(100) NOT NULL COMMENT '开方时药品名称快照，避免药品字典变更影响历史处方展示',
    specification VARCHAR(100) NOT NULL COMMENT '开方时药品规格快照',
    dosage VARCHAR(100) NOT NULL COMMENT '单次用量，如一次1片、一次5ml',
    frequency VARCHAR(100) NOT NULL COMMENT '用药频次，如每日三次、睡前一次',
    usage_method VARCHAR(100) NOT NULL COMMENT '用药方式，如口服、外用、静脉滴注',
    days INT UNSIGNED NOT NULL DEFAULT 1 COMMENT '用药天数',
    quantity INT UNSIGNED NOT NULL COMMENT '开药数量',
    unit_price DECIMAL(10,2) NOT NULL COMMENT '开方时药品单价，单位元',
    amount DECIMAL(10,2) NOT NULL COMMENT '该药品明细金额，等于数量乘以单价',
    remark VARCHAR(255) DEFAULT NULL COMMENT '单项药品备注，如饭后服用、忌酒等',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录最后更新时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    KEY idx_prescription_item_prescription_id (prescription_id),
    KEY idx_prescription_item_medicine_id (medicine_id),
    CONSTRAINT fk_prescription_item_prescription_id FOREIGN KEY (prescription_id) REFERENCES prescription (id),
    CONSTRAINT fk_prescription_item_medicine_id FOREIGN KEY (medicine_id) REFERENCES medicine (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='处方明细表，记录处方中每一种药品的用法用量和金额信息';
