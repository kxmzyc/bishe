SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

CREATE DATABASE IF NOT EXISTS campus_recruitment
DEFAULT CHARACTER SET utf8mb4
DEFAULT COLLATE utf8mb4_general_ci;

USE campus_recruitment;

DROP TABLE IF EXISTS notification_message;
DROP TABLE IF EXISTS job_fair_registration;
DROP TABLE IF EXISTS job_fair;
DROP TABLE IF EXISTS offer_record;
DROP TABLE IF EXISTS interview_schedule;
DROP TABLE IF EXISTS job_application;
DROP TABLE IF EXISTS resume;
DROP TABLE IF EXISTS job_position;
DROP TABLE IF EXISTS recruiter_profile;
DROP TABLE IF EXISTS enterprise_profile;
DROP TABLE IF EXISTS student_profile;
DROP TABLE IF EXISTS sys_user;
DROP TABLE IF EXISTS sys_role;

SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE sys_role (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '角色主键ID',
    role_code VARCHAR(50) NOT NULL COMMENT '角色编码，如ADMIN、STUDENT、ENTERPRISE、TEACHER，用于后端权限判断',
    role_name VARCHAR(50) NOT NULL COMMENT '角色名称，如系统管理员、学生、企业用户、就业老师',
    role_desc VARCHAR(255) DEFAULT NULL COMMENT '角色说明，描述该角色在校园招聘系统中的职责范围',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '角色状态：0-禁用，1-启用',
    sort_order INT NOT NULL DEFAULT 0 COMMENT '角色排序值，数值越小展示越靠前',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_sys_role_role_code (role_code),
    KEY idx_sys_role_status (status),
    CONSTRAINT ck_sys_role_status CHECK (status IN (0, 1)),
    CONSTRAINT ck_sys_role_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='系统角色表，维护用户权限角色基础数据';

CREATE TABLE sys_user (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '用户主键ID',
    role_id BIGINT UNSIGNED NOT NULL COMMENT '角色ID，关联sys_role.id，决定用户身份和权限',
    username VARCHAR(50) NOT NULL COMMENT '登录账号，系统内唯一，可使用学号、工号或企业账号',
    password_hash VARCHAR(100) NOT NULL COMMENT '登录密码密文，建议使用BCrypt加密后的哈希值',
    real_name VARCHAR(50) NOT NULL COMMENT '用户真实姓名或企业联系人姓名',
    mobile VARCHAR(20) DEFAULT NULL COMMENT '手机号码，用于接收招聘通知和登录校验',
    email VARCHAR(100) DEFAULT NULL COMMENT '电子邮箱，用于账号找回、投递通知和企业联系',
    avatar_url VARCHAR(255) DEFAULT NULL COMMENT '头像图片访问地址，可为空',
    gender TINYINT DEFAULT 0 COMMENT '性别：0-未知，1-男，2-女',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '账号状态：0-禁用，1-正常，2-待审核',
    last_login_time DATETIME DEFAULT NULL COMMENT '最近一次登录时间，用于审计和活跃度统计',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_sys_user_username (username),
    UNIQUE KEY uk_sys_user_mobile (mobile),
    UNIQUE KEY uk_sys_user_email (email),
    KEY idx_sys_user_role_id (role_id),
    KEY idx_sys_user_status (status),
    CONSTRAINT fk_sys_user_role_id FOREIGN KEY (role_id) REFERENCES sys_role (id),
    CONSTRAINT ck_sys_user_gender CHECK (gender IN (0, 1, 2)),
    CONSTRAINT ck_sys_user_status CHECK (status IN (0, 1, 2)),
    CONSTRAINT ck_sys_user_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='系统用户表，保存学生、企业、教师和管理员的统一登录信息';

CREATE TABLE student_profile (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '学生档案主键ID',
    user_id BIGINT UNSIGNED NOT NULL COMMENT '用户ID，关联sys_user.id，一个学生用户对应一份学生档案',
    student_no VARCHAR(30) NOT NULL COMMENT '学号，学校内唯一，用于学生身份识别',
    college VARCHAR(100) NOT NULL COMMENT '所属学院名称，如计算机学院',
    major VARCHAR(100) NOT NULL COMMENT '专业名称，如软件工程、计算机科学与技术',
    grade_year SMALLINT NOT NULL COMMENT '入学年份，如2021',
    graduation_year SMALLINT NOT NULL COMMENT '毕业年份，如2025',
    education_level TINYINT NOT NULL DEFAULT 3 COMMENT '学历层次：1-专科，2-本科，3-硕士，4-博士',
    gpa DECIMAL(3,2) DEFAULT NULL COMMENT '平均绩点，范围通常为0.00到5.00',
    employment_status TINYINT NOT NULL DEFAULT 0 COMMENT '就业状态：0-未就业，1-求职中，2-已签约，3-升学，4-其他',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_student_profile_user_id (user_id),
    UNIQUE KEY uk_student_profile_student_no (student_no),
    KEY idx_student_profile_major (major),
    KEY idx_student_profile_graduation_year (graduation_year),
    KEY idx_student_profile_employment_status (employment_status),
    CONSTRAINT fk_student_profile_user_id FOREIGN KEY (user_id) REFERENCES sys_user (id),
    CONSTRAINT ck_student_profile_education_level CHECK (education_level IN (1, 2, 3, 4)),
    CONSTRAINT ck_student_profile_employment_status CHECK (employment_status IN (0, 1, 2, 3, 4)),
    CONSTRAINT ck_student_profile_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='学生档案表，保存学生学籍、专业、毕业年份和就业状态信息';

CREATE TABLE enterprise_profile (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '企业档案主键ID',
    user_id BIGINT UNSIGNED NOT NULL COMMENT '企业主账号用户ID，关联sys_user.id',
    enterprise_name VARCHAR(150) NOT NULL COMMENT '企业名称，需与营业执照或招聘主体名称一致',
    unified_credit_code VARCHAR(30) NOT NULL COMMENT '统一社会信用代码，用于企业资质审核',
    industry VARCHAR(80) NOT NULL COMMENT '所属行业，如互联网、制造业、金融、教育等',
    company_size TINYINT NOT NULL DEFAULT 1 COMMENT '企业规模：1-少于50人，2-50至200人，3-200至1000人，4-1000人以上',
    province VARCHAR(50) NOT NULL COMMENT '企业所在省份',
    city VARCHAR(50) NOT NULL COMMENT '企业所在城市',
    address VARCHAR(255) DEFAULT NULL COMMENT '企业详细办公地址',
    website VARCHAR(255) DEFAULT NULL COMMENT '企业官方网站地址',
    description TEXT DEFAULT NULL COMMENT '企业简介，用于招聘详情页展示',
    audit_status TINYINT NOT NULL DEFAULT 0 COMMENT '审核状态：0-待审核，1-审核通过，2-审核拒绝',
    audit_remark VARCHAR(255) DEFAULT NULL COMMENT '审核备注，记录就业老师或管理员的审核意见',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_enterprise_profile_user_id (user_id),
    UNIQUE KEY uk_enterprise_profile_credit_code (unified_credit_code),
    KEY idx_enterprise_profile_name (enterprise_name),
    KEY idx_enterprise_profile_industry (industry),
    KEY idx_enterprise_profile_audit_status (audit_status),
    CONSTRAINT fk_enterprise_profile_user_id FOREIGN KEY (user_id) REFERENCES sys_user (id),
    CONSTRAINT ck_enterprise_profile_company_size CHECK (company_size IN (1, 2, 3, 4)),
    CONSTRAINT ck_enterprise_profile_audit_status CHECK (audit_status IN (0, 1, 2)),
    CONSTRAINT ck_enterprise_profile_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='企业档案表，保存入驻校园招聘系统的企业主体信息和审核状态';

CREATE TABLE recruiter_profile (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '招聘人员档案主键ID',
    user_id BIGINT UNSIGNED NOT NULL COMMENT '招聘人员用户ID，关联sys_user.id',
    enterprise_id BIGINT UNSIGNED NOT NULL COMMENT '所属企业ID，关联enterprise_profile.id',
    position_title VARCHAR(80) DEFAULT NULL COMMENT '招聘人员职务，如HR经理、招聘专员',
    contact_name VARCHAR(50) NOT NULL COMMENT '招聘联系人姓名',
    contact_mobile VARCHAR(20) NOT NULL COMMENT '招聘联系人手机号码',
    contact_email VARCHAR(100) DEFAULT NULL COMMENT '招聘联系人邮箱',
    is_primary_contact TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否为企业主联系人：0-否，1-是',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '招聘人员状态：0-停用，1-启用',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_recruiter_profile_user_id (user_id),
    KEY idx_recruiter_profile_enterprise_id (enterprise_id),
    KEY idx_recruiter_profile_contact_mobile (contact_mobile),
    CONSTRAINT fk_recruiter_profile_user_id FOREIGN KEY (user_id) REFERENCES sys_user (id),
    CONSTRAINT fk_recruiter_profile_enterprise_id FOREIGN KEY (enterprise_id) REFERENCES enterprise_profile (id),
    CONSTRAINT ck_recruiter_profile_primary CHECK (is_primary_contact IN (0, 1)),
    CONSTRAINT ck_recruiter_profile_status CHECK (status IN (0, 1)),
    CONSTRAINT ck_recruiter_profile_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='企业招聘人员表，保存企业HR联系人及其所属企业关系';

CREATE TABLE job_position (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '招聘岗位主键ID',
    enterprise_id BIGINT UNSIGNED NOT NULL COMMENT '发布岗位的企业ID，关联enterprise_profile.id',
    recruiter_id BIGINT UNSIGNED NOT NULL COMMENT '岗位发布人ID，关联recruiter_profile.id',
    job_name VARCHAR(120) NOT NULL COMMENT '岗位名称，如Java开发工程师、前端开发实习生',
    job_type TINYINT NOT NULL DEFAULT 1 COMMENT '岗位类型：1-全职，2-实习，3-兼职，4-校招管培生',
    work_city VARCHAR(80) NOT NULL COMMENT '工作城市，如广州、深圳、上海',
    work_address VARCHAR(255) DEFAULT NULL COMMENT '详细工作地点或办公地址',
    recruit_count INT NOT NULL DEFAULT 1 COMMENT '招聘人数',
    min_salary DECIMAL(10,2) DEFAULT NULL COMMENT '最低月薪，单位元',
    max_salary DECIMAL(10,2) DEFAULT NULL COMMENT '最高月薪，单位元',
    education_requirement TINYINT NOT NULL DEFAULT 2 COMMENT '学历要求：1-专科及以上，2-本科及以上，3-硕士及以上，4-博士',
    major_requirement VARCHAR(255) DEFAULT NULL COMMENT '专业要求，如计算机相关专业，不限专业可填写不限',
    job_description TEXT NOT NULL COMMENT '岗位职责描述，展示给学生查看',
    job_requirement TEXT NOT NULL COMMENT '任职要求描述，展示岗位技能、经验、证书要求',
    publish_status TINYINT NOT NULL DEFAULT 0 COMMENT '发布状态：0-草稿，1-待审核，2-已发布，3-审核拒绝，4-已下架',
    publish_time DATETIME DEFAULT NULL COMMENT '岗位正式发布时间，状态为已发布时记录',
    deadline_date DATE NOT NULL COMMENT '简历投递截止日期',
    view_count INT NOT NULL DEFAULT 0 COMMENT '岗位浏览次数，用于热门岗位统计',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    KEY idx_job_position_enterprise_id (enterprise_id),
    KEY idx_job_position_recruiter_id (recruiter_id),
    KEY idx_job_position_city_type (work_city, job_type),
    KEY idx_job_position_publish_status (publish_status),
    KEY idx_job_position_deadline_date (deadline_date),
    CONSTRAINT fk_job_position_enterprise_id FOREIGN KEY (enterprise_id) REFERENCES enterprise_profile (id),
    CONSTRAINT fk_job_position_recruiter_id FOREIGN KEY (recruiter_id) REFERENCES recruiter_profile (id),
    CONSTRAINT ck_job_position_job_type CHECK (job_type IN (1, 2, 3, 4)),
    CONSTRAINT ck_job_position_education CHECK (education_requirement IN (1, 2, 3, 4)),
    CONSTRAINT ck_job_position_publish_status CHECK (publish_status IN (0, 1, 2, 3, 4)),
    CONSTRAINT ck_job_position_recruit_count CHECK (recruit_count > 0),
    CONSTRAINT ck_job_position_salary CHECK (min_salary IS NULL OR max_salary IS NULL OR max_salary >= min_salary),
    CONSTRAINT ck_job_position_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='招聘岗位表，保存企业发布的校园招聘职位信息';

CREATE TABLE resume (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '简历主键ID',
    student_id BIGINT UNSIGNED NOT NULL COMMENT '学生档案ID，关联student_profile.id',
    resume_name VARCHAR(100) NOT NULL COMMENT '简历名称，如默认简历、Java后端求职简历',
    expected_position VARCHAR(120) DEFAULT NULL COMMENT '期望岗位名称',
    expected_city VARCHAR(80) DEFAULT NULL COMMENT '期望工作城市',
    expected_salary DECIMAL(10,2) DEFAULT NULL COMMENT '期望月薪，单位元',
    self_evaluation TEXT DEFAULT NULL COMMENT '自我评价，概述学生优势、技能和求职意向',
    skills TEXT DEFAULT NULL COMMENT '技能特长，如Java、Vue3、MySQL、Spring Boot等',
    project_experience TEXT DEFAULT NULL COMMENT '项目经历，记录课程项目、实习项目或毕业设计项目',
    internship_experience TEXT DEFAULT NULL COMMENT '实习经历，记录实习公司、岗位、时间和工作内容',
    certificate_info TEXT DEFAULT NULL COMMENT '证书信息，如英语四六级、软考、竞赛获奖等',
    attachment_url VARCHAR(255) DEFAULT NULL COMMENT '附件简历文件地址，支持PDF或Word文件',
    is_default TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否默认简历：0-否，1-是',
    visibility TINYINT NOT NULL DEFAULT 1 COMMENT '简历可见性：0-仅自己可见，1-投递企业可见，2-平台企业可见',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    KEY idx_resume_student_id (student_id),
    KEY idx_resume_expected_city (expected_city),
    KEY idx_resume_is_default (is_default),
    CONSTRAINT fk_resume_student_id FOREIGN KEY (student_id) REFERENCES student_profile (id),
    CONSTRAINT ck_resume_is_default CHECK (is_default IN (0, 1)),
    CONSTRAINT ck_resume_visibility CHECK (visibility IN (0, 1, 2)),
    CONSTRAINT ck_resume_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='学生简历表，保存学生在线简历、附件简历和求职意向信息';

CREATE TABLE job_application (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '岗位投递主键ID',
    job_id BIGINT UNSIGNED NOT NULL COMMENT '岗位ID，关联job_position.id',
    student_id BIGINT UNSIGNED NOT NULL COMMENT '投递学生档案ID，关联student_profile.id',
    resume_id BIGINT UNSIGNED NOT NULL COMMENT '投递使用的简历ID，关联resume.id',
    application_no VARCHAR(40) NOT NULL COMMENT '投递编号，系统生成，用于学生和企业查询投递记录',
    apply_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '投递时间',
    status TINYINT NOT NULL DEFAULT 0 COMMENT '投递状态：0-已投递，1-企业已查看，2-进入面试，3-不合适，4-已录用，5-学生撤回',
    enterprise_remark VARCHAR(255) DEFAULT NULL COMMENT '企业处理备注，如不合适原因或面试说明',
    student_remark VARCHAR(255) DEFAULT NULL COMMENT '学生投递备注，如补充说明或撤回原因',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_job_application_no (application_no),
    UNIQUE KEY uk_job_application_job_student (job_id, student_id),
    KEY idx_job_application_student_id (student_id),
    KEY idx_job_application_resume_id (resume_id),
    KEY idx_job_application_status (status),
    KEY idx_job_application_apply_time (apply_time),
    CONSTRAINT fk_job_application_job_id FOREIGN KEY (job_id) REFERENCES job_position (id),
    CONSTRAINT fk_job_application_student_id FOREIGN KEY (student_id) REFERENCES student_profile (id),
    CONSTRAINT fk_job_application_resume_id FOREIGN KEY (resume_id) REFERENCES resume (id),
    CONSTRAINT ck_job_application_status CHECK (status IN (0, 1, 2, 3, 4, 5)),
    CONSTRAINT ck_job_application_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='岗位投递表，记录学生对招聘岗位的简历投递及处理进度';

CREATE TABLE interview_schedule (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '面试安排主键ID',
    application_id BIGINT UNSIGNED NOT NULL COMMENT '投递记录ID，关联job_application.id',
    interviewer_id BIGINT UNSIGNED DEFAULT NULL COMMENT '面试官或招聘人员用户ID，关联sys_user.id，可为空表示暂未指定',
    interview_round TINYINT NOT NULL DEFAULT 1 COMMENT '面试轮次：1-一面，2-二面，3-三面，4-终面',
    interview_type TINYINT NOT NULL DEFAULT 1 COMMENT '面试方式：1-线上，2-线下，3-电话',
    start_time DATETIME NOT NULL COMMENT '面试开始时间',
    end_time DATETIME NOT NULL COMMENT '面试结束时间',
    location VARCHAR(255) DEFAULT NULL COMMENT '面试地点或线上会议链接',
    status TINYINT NOT NULL DEFAULT 0 COMMENT '面试状态：0-待确认，1-已确认，2-已完成，3-已取消，4-学生缺席，5-企业缺席',
    result TINYINT DEFAULT NULL COMMENT '面试结果：0-未通过，1-通过，2-待定，空值表示尚未出结果',
    feedback VARCHAR(500) DEFAULT NULL COMMENT '面试反馈，记录企业对学生表现的评价',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_interview_schedule_application_round (application_id, interview_round),
    KEY idx_interview_schedule_interviewer_id (interviewer_id),
    KEY idx_interview_schedule_start_time (start_time),
    KEY idx_interview_schedule_status (status),
    CONSTRAINT fk_interview_schedule_application_id FOREIGN KEY (application_id) REFERENCES job_application (id),
    CONSTRAINT fk_interview_schedule_interviewer_id FOREIGN KEY (interviewer_id) REFERENCES sys_user (id),
    CONSTRAINT ck_interview_schedule_round CHECK (interview_round IN (1, 2, 3, 4)),
    CONSTRAINT ck_interview_schedule_type CHECK (interview_type IN (1, 2, 3)),
    CONSTRAINT ck_interview_schedule_status CHECK (status IN (0, 1, 2, 3, 4, 5)),
    CONSTRAINT ck_interview_schedule_result CHECK (result IS NULL OR result IN (0, 1, 2)),
    CONSTRAINT ck_interview_schedule_time CHECK (end_time > start_time),
    CONSTRAINT ck_interview_schedule_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='面试安排表，记录企业对学生投递岗位后的面试时间、方式和结果';

CREATE TABLE offer_record (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '录用通知主键ID',
    application_id BIGINT UNSIGNED NOT NULL COMMENT '投递记录ID，关联job_application.id，一个投递通常对应一份最终Offer',
    offer_no VARCHAR(40) NOT NULL COMMENT 'Offer编号，系统生成，用于录用通知追踪',
    salary_amount DECIMAL(10,2) DEFAULT NULL COMMENT '录用月薪金额，单位元，可根据企业策略为空',
    work_city VARCHAR(80) NOT NULL COMMENT '录用工作城市',
    report_date DATE DEFAULT NULL COMMENT '预计报到日期',
    probation_months TINYINT DEFAULT NULL COMMENT '试用期月数，如3或6',
    offer_content TEXT NOT NULL COMMENT '录用通知正文，包含岗位、薪资、报到要求等内容',
    status TINYINT NOT NULL DEFAULT 0 COMMENT 'Offer状态：0-待学生确认，1-学生接受，2-学生拒绝，3-企业撤回，4-已过期',
    response_time DATETIME DEFAULT NULL COMMENT '学生响应Offer的时间，接受或拒绝时记录',
    expire_time DATETIME DEFAULT NULL COMMENT 'Offer过期时间，超过该时间学生未响应则可标记过期',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_offer_record_application_id (application_id),
    UNIQUE KEY uk_offer_record_offer_no (offer_no),
    KEY idx_offer_record_status (status),
    KEY idx_offer_record_report_date (report_date),
    CONSTRAINT fk_offer_record_application_id FOREIGN KEY (application_id) REFERENCES job_application (id),
    CONSTRAINT ck_offer_record_status CHECK (status IN (0, 1, 2, 3, 4)),
    CONSTRAINT ck_offer_record_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='录用通知表，记录企业向学生发放的Offer及学生确认结果';

CREATE TABLE job_fair (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '招聘会主键ID',
    organizer_id BIGINT UNSIGNED NOT NULL COMMENT '组织者用户ID，关联sys_user.id，通常为就业老师或管理员',
    fair_name VARCHAR(150) NOT NULL COMMENT '招聘会名称，如2025届春季校园双选会',
    fair_type TINYINT NOT NULL DEFAULT 1 COMMENT '招聘会类型：1-线下招聘会，2-线上招聘会，3-宣讲会',
    start_time DATETIME NOT NULL COMMENT '招聘会开始时间',
    end_time DATETIME NOT NULL COMMENT '招聘会结束时间',
    location VARCHAR(255) DEFAULT NULL COMMENT '招聘会地点或线上会议入口',
    max_enterprise_count INT NOT NULL DEFAULT 0 COMMENT '企业报名上限，0表示不限制',
    description TEXT DEFAULT NULL COMMENT '招聘会介绍，说明活动背景、参会要求和注意事项',
    registration_deadline DATETIME NOT NULL COMMENT '企业报名截止时间',
    status TINYINT NOT NULL DEFAULT 0 COMMENT '招聘会状态：0-筹备中，1-报名中，2-进行中，3-已结束，4-已取消',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    KEY idx_job_fair_organizer_id (organizer_id),
    KEY idx_job_fair_time (start_time, end_time),
    KEY idx_job_fair_status (status),
    CONSTRAINT fk_job_fair_organizer_id FOREIGN KEY (organizer_id) REFERENCES sys_user (id),
    CONSTRAINT ck_job_fair_type CHECK (fair_type IN (1, 2, 3)),
    CONSTRAINT ck_job_fair_status CHECK (status IN (0, 1, 2, 3, 4)),
    CONSTRAINT ck_job_fair_time CHECK (end_time > start_time),
    CONSTRAINT ck_job_fair_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='招聘会表，保存学校组织的线上线下招聘会和宣讲会信息';

CREATE TABLE job_fair_registration (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '招聘会报名主键ID',
    fair_id BIGINT UNSIGNED NOT NULL COMMENT '招聘会ID，关联job_fair.id',
    enterprise_id BIGINT UNSIGNED NOT NULL COMMENT '报名企业ID，关联enterprise_profile.id',
    recruiter_id BIGINT UNSIGNED NOT NULL COMMENT '报名联系人ID，关联recruiter_profile.id',
    booth_no VARCHAR(30) DEFAULT NULL COMMENT '展位号，线下招聘会审核通过后分配',
    join_type TINYINT NOT NULL DEFAULT 1 COMMENT '参会方式：1-线下展位，2-线上直播，3-线上简历接收',
    applied_job_count INT NOT NULL DEFAULT 0 COMMENT '本次招聘会拟发布或关联的岗位数量',
    audit_status TINYINT NOT NULL DEFAULT 0 COMMENT '报名审核状态：0-待审核，1-审核通过，2-审核拒绝，3-企业取消',
    audit_remark VARCHAR(255) DEFAULT NULL COMMENT '报名审核备注，说明通过、拒绝或取消原因',
    audit_time DATETIME DEFAULT NULL COMMENT '报名审核时间',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_job_fair_registration_fair_enterprise (fair_id, enterprise_id),
    UNIQUE KEY uk_job_fair_registration_fair_booth (fair_id, booth_no),
    KEY idx_job_fair_registration_enterprise_id (enterprise_id),
    KEY idx_job_fair_registration_recruiter_id (recruiter_id),
    KEY idx_job_fair_registration_audit_status (audit_status),
    CONSTRAINT fk_job_fair_registration_fair_id FOREIGN KEY (fair_id) REFERENCES job_fair (id),
    CONSTRAINT fk_job_fair_registration_enterprise_id FOREIGN KEY (enterprise_id) REFERENCES enterprise_profile (id),
    CONSTRAINT fk_job_fair_registration_recruiter_id FOREIGN KEY (recruiter_id) REFERENCES recruiter_profile (id),
    CONSTRAINT ck_job_fair_registration_join_type CHECK (join_type IN (1, 2, 3)),
    CONSTRAINT ck_job_fair_registration_audit_status CHECK (audit_status IN (0, 1, 2, 3)),
    CONSTRAINT ck_job_fair_registration_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='招聘会企业报名表，记录企业报名招聘会、审核状态和展位分配信息';

CREATE TABLE notification_message (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '消息通知主键ID',
    receiver_user_id BIGINT UNSIGNED NOT NULL COMMENT '接收人用户ID，关联sys_user.id',
    sender_user_id BIGINT UNSIGNED DEFAULT NULL COMMENT '发送人用户ID，关联sys_user.id，系统自动发送时可为空',
    message_type TINYINT NOT NULL DEFAULT 1 COMMENT '消息类型：1-系统通知，2-投递进度，3-面试通知，4-Offer通知，5-招聘会通知',
    title VARCHAR(150) NOT NULL COMMENT '消息标题，用于通知列表展示',
    content TEXT NOT NULL COMMENT '消息正文，记录通知的详细内容',
    related_type VARCHAR(50) DEFAULT NULL COMMENT '关联业务类型，如JOB_APPLICATION、INTERVIEW、OFFER、JOB_FAIR',
    related_id BIGINT UNSIGNED DEFAULT NULL COMMENT '关联业务数据ID，根据related_type指向对应业务表主键',
    read_status TINYINT NOT NULL DEFAULT 0 COMMENT '阅读状态：0-未读，1-已读',
    read_time DATETIME DEFAULT NULL COMMENT '阅读时间，用户查看消息时记录',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    KEY idx_notification_receiver_status (receiver_user_id, read_status),
    KEY idx_notification_sender_user_id (sender_user_id),
    KEY idx_notification_message_type (message_type),
    KEY idx_notification_related (related_type, related_id),
    CONSTRAINT fk_notification_receiver_user_id FOREIGN KEY (receiver_user_id) REFERENCES sys_user (id),
    CONSTRAINT fk_notification_sender_user_id FOREIGN KEY (sender_user_id) REFERENCES sys_user (id),
    CONSTRAINT ck_notification_message_type CHECK (message_type IN (1, 2, 3, 4, 5)),
    CONSTRAINT ck_notification_read_status CHECK (read_status IN (0, 1)),
    CONSTRAINT ck_notification_is_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='消息通知表，记录系统向学生、企业和教师发送的业务提醒';

INSERT INTO sys_role (
    role_code,
    role_name,
    role_desc,
    status,
    sort_order
) VALUES
('ADMIN', '系统管理员', '负责系统用户、企业审核、招聘数据和基础配置管理', 1, 1),
('TEACHER', '就业老师', '负责招聘会组织、企业入驻审核和学生就业跟踪', 1, 2),
('STUDENT', '学生', '负责维护个人简历、浏览岗位、投递简历和确认Offer', 1, 3),
('ENTERPRISE', '企业用户', '负责企业档案维护、岗位发布、简历筛选和面试安排', 1, 4);
