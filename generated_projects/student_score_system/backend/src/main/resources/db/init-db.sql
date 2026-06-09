SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

DROP DATABASE IF EXISTS student_grade_management;
CREATE DATABASE student_grade_management DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE student_grade_management;

DROP TABLE IF EXISTS student_score;
DROP TABLE IF EXISTS teaching_task;
DROP TABLE IF EXISTS course;
DROP TABLE IF EXISTS teacher;
DROP TABLE IF EXISTS student;
DROP TABLE IF EXISTS class_info;
DROP TABLE IF EXISTS major;
DROP TABLE IF EXISTS department;
DROP TABLE IF EXISTS sys_user;
DROP TABLE IF EXISTS sys_role;

CREATE TABLE sys_role (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID，角色唯一标识',
    role_code VARCHAR(50) NOT NULL COMMENT '角色编码，如ADMIN、TEACHER、STUDENT，用于权限判断',
    role_name VARCHAR(50) NOT NULL COMMENT '角色名称，如系统管理员、任课教师、学生',
    role_sort INT NOT NULL DEFAULT 0 COMMENT '角色排序值，数值越小显示越靠前',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '角色状态：0-禁用，1-启用',
    remark VARCHAR(255) DEFAULT NULL COMMENT '角色备注说明，用于描述角色职责范围',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录数据首次写入时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录数据最后修改时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_sys_role_code (role_code),
    KEY idx_sys_role_status (status),
    CONSTRAINT chk_sys_role_status CHECK (status IN (0, 1)),
    CONSTRAINT chk_sys_role_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='系统角色表，维护学生成绩管理系统中的用户角色信息';

CREATE TABLE sys_user (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID，用户唯一标识',
    role_id BIGINT UNSIGNED NOT NULL COMMENT '角色ID，关联sys_role.id，表示用户所属角色',
    username VARCHAR(50) NOT NULL COMMENT '登录用户名，全系统唯一，用于登录认证',
    password_hash VARCHAR(100) NOT NULL COMMENT '登录密码哈希值，禁止存储明文密码',
    real_name VARCHAR(50) NOT NULL COMMENT '用户真实姓名，用于页面展示和业务审核',
    gender TINYINT DEFAULT NULL COMMENT '性别：0-未知，1-男，2-女',
    mobile VARCHAR(20) DEFAULT NULL COMMENT '手机号码，用于联系和找回账号',
    email VARCHAR(100) DEFAULT NULL COMMENT '电子邮箱，用于通知和账号绑定',
    avatar_url VARCHAR(255) DEFAULT NULL COMMENT '头像URL，保存用户头像文件访问地址',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '账号状态：0-禁用，1-启用',
    last_login_time DATETIME DEFAULT NULL COMMENT '最后登录时间，用于安全审计',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录账号创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录账号最后修改时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_sys_user_username (username),
    UNIQUE KEY uk_sys_user_mobile (mobile),
    UNIQUE KEY uk_sys_user_email (email),
    KEY idx_sys_user_role_id (role_id),
    KEY idx_sys_user_status (status),
    CONSTRAINT fk_sys_user_role FOREIGN KEY (role_id) REFERENCES sys_role (id),
    CONSTRAINT chk_sys_user_gender CHECK (gender IS NULL OR gender IN (0, 1, 2)),
    CONSTRAINT chk_sys_user_status CHECK (status IN (0, 1)),
    CONSTRAINT chk_sys_user_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='系统用户表，保存管理员、教师、学生的统一登录账号信息';

CREATE TABLE department (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID，院系唯一标识',
    department_code VARCHAR(30) NOT NULL COMMENT '院系编码，如CS、MATH，用于业务唯一识别',
    department_name VARCHAR(100) NOT NULL COMMENT '院系名称，如计算机学院、数学学院',
    leader_name VARCHAR(50) DEFAULT NULL COMMENT '院系负责人姓名，用于教务管理展示',
    contact_phone VARCHAR(20) DEFAULT NULL COMMENT '院系联系电话',
    office_location VARCHAR(100) DEFAULT NULL COMMENT '院系办公地点',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '院系状态：0-停用，1-启用',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录院系数据创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录院系数据最后修改时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_department_code (department_code),
    UNIQUE KEY uk_department_name (department_name),
    KEY idx_department_status (status),
    CONSTRAINT chk_department_status CHECK (status IN (0, 1)),
    CONSTRAINT chk_department_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='院系表，维护学校院系基础信息';

CREATE TABLE major (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID，专业唯一标识',
    department_id BIGINT UNSIGNED NOT NULL COMMENT '院系ID，关联department.id，表示专业所属院系',
    major_code VARCHAR(30) NOT NULL COMMENT '专业编码，如080901，用于专业唯一识别',
    major_name VARCHAR(100) NOT NULL COMMENT '专业名称，如计算机科学与技术',
    education_years TINYINT NOT NULL DEFAULT 4 COMMENT '标准学制年限，通常为3、4或5年',
    degree_type VARCHAR(50) DEFAULT NULL COMMENT '授予学位类型，如工学学士、理学学士',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '专业状态：0-停用，1-启用',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录专业数据创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录专业数据最后修改时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_major_code (major_code),
    KEY idx_major_department_id (department_id),
    KEY idx_major_status (status),
    CONSTRAINT fk_major_department FOREIGN KEY (department_id) REFERENCES department (id),
    CONSTRAINT chk_major_education_years CHECK (education_years BETWEEN 1 AND 8),
    CONSTRAINT chk_major_status CHECK (status IN (0, 1)),
    CONSTRAINT chk_major_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='专业表，维护院系下属专业信息';

CREATE TABLE class_info (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID，班级唯一标识',
    major_id BIGINT UNSIGNED NOT NULL COMMENT '专业ID，关联major.id，表示班级所属专业',
    class_code VARCHAR(30) NOT NULL COMMENT '班级编码，如CS202201，用于班级唯一识别',
    class_name VARCHAR(100) NOT NULL COMMENT '班级名称，如计科2022级1班',
    grade_year SMALLINT NOT NULL COMMENT '入学年份，如2022，用于区分年级',
    head_teacher_id BIGINT UNSIGNED DEFAULT NULL COMMENT '班主任教师ID，关联teacher.id；建表后通过外键补充约束',
    student_count INT NOT NULL DEFAULT 0 COMMENT '班级学生人数冗余统计值，可由学生表定期同步',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '班级状态：0-停用，1-启用',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录班级数据创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录班级数据最后修改时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_class_info_code (class_code),
    KEY idx_class_info_major_id (major_id),
    KEY idx_class_info_grade_year (grade_year),
    KEY idx_class_info_head_teacher_id (head_teacher_id),
    CONSTRAINT fk_class_info_major FOREIGN KEY (major_id) REFERENCES major (id),
    CONSTRAINT chk_class_info_grade_year CHECK (grade_year BETWEEN 2000 AND 2100),
    CONSTRAINT chk_class_info_student_count CHECK (student_count >= 0),
    CONSTRAINT chk_class_info_status CHECK (status IN (0, 1)),
    CONSTRAINT chk_class_info_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='班级表，维护专业下的行政班级信息';

CREATE TABLE student (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID，学生唯一标识',
    user_id BIGINT UNSIGNED DEFAULT NULL COMMENT '用户ID，关联sys_user.id，用于学生登录系统',
    class_id BIGINT UNSIGNED NOT NULL COMMENT '班级ID，关联class_info.id，表示学生所属班级',
    student_no VARCHAR(30) NOT NULL COMMENT '学号，全校唯一，是学生业务身份标识',
    student_name VARCHAR(50) NOT NULL COMMENT '学生姓名，用于成绩登记和查询展示',
    gender TINYINT NOT NULL DEFAULT 0 COMMENT '性别：0-未知，1-男，2-女',
    birthday DATE DEFAULT NULL COMMENT '出生日期，用于学生档案管理',
    id_card_no VARCHAR(18) DEFAULT NULL COMMENT '身份证号，可为空，需在应用层脱敏展示',
    enrollment_date DATE NOT NULL COMMENT '入学日期，用于学籍管理',
    graduation_date DATE DEFAULT NULL COMMENT '毕业日期，未毕业学生为空',
    student_status TINYINT NOT NULL DEFAULT 1 COMMENT '学籍状态：0-休学，1-在读，2-毕业，3-退学',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录学生数据创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录学生数据最后修改时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_student_no (student_no),
    UNIQUE KEY uk_student_user_id (user_id),
    UNIQUE KEY uk_student_id_card_no (id_card_no),
    KEY idx_student_class_id (class_id),
    KEY idx_student_name (student_name),
    KEY idx_student_status (student_status),
    CONSTRAINT fk_student_user FOREIGN KEY (user_id) REFERENCES sys_user (id),
    CONSTRAINT fk_student_class FOREIGN KEY (class_id) REFERENCES class_info (id),
    CONSTRAINT chk_student_gender CHECK (gender IN (0, 1, 2)),
    CONSTRAINT chk_student_status CHECK (student_status IN (0, 1, 2, 3)),
    CONSTRAINT chk_student_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='学生表，维护学生学籍和班级归属信息';

CREATE TABLE teacher (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID，教师唯一标识',
    user_id BIGINT UNSIGNED DEFAULT NULL COMMENT '用户ID，关联sys_user.id，用于教师登录系统',
    department_id BIGINT UNSIGNED NOT NULL COMMENT '院系ID，关联department.id，表示教师所属院系',
    teacher_no VARCHAR(30) NOT NULL COMMENT '教师工号，全校唯一，是教师业务身份标识',
    teacher_name VARCHAR(50) NOT NULL COMMENT '教师姓名，用于课程安排和成绩录入展示',
    gender TINYINT NOT NULL DEFAULT 0 COMMENT '性别：0-未知，1-男，2-女',
    title VARCHAR(50) DEFAULT NULL COMMENT '职称，如讲师、副教授、教授',
    hire_date DATE DEFAULT NULL COMMENT '入职日期，用于教师档案管理',
    teacher_status TINYINT NOT NULL DEFAULT 1 COMMENT '教师状态：0-离职，1-在职，2-停聘',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录教师数据创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录教师数据最后修改时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_teacher_no (teacher_no),
    UNIQUE KEY uk_teacher_user_id (user_id),
    KEY idx_teacher_department_id (department_id),
    KEY idx_teacher_name (teacher_name),
    KEY idx_teacher_status (teacher_status),
    CONSTRAINT fk_teacher_user FOREIGN KEY (user_id) REFERENCES sys_user (id),
    CONSTRAINT fk_teacher_department FOREIGN KEY (department_id) REFERENCES department (id),
    CONSTRAINT chk_teacher_gender CHECK (gender IN (0, 1, 2)),
    CONSTRAINT chk_teacher_status CHECK (teacher_status IN (0, 1, 2)),
    CONSTRAINT chk_teacher_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='教师表，维护教师档案和院系归属信息';

ALTER TABLE class_info
    ADD CONSTRAINT fk_class_info_head_teacher FOREIGN KEY (head_teacher_id) REFERENCES teacher (id);

CREATE TABLE course (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID，课程唯一标识',
    department_id BIGINT UNSIGNED NOT NULL COMMENT '开课院系ID，关联department.id，表示课程归属院系',
    course_code VARCHAR(30) NOT NULL COMMENT '课程编码，全校唯一，如CS101',
    course_name VARCHAR(100) NOT NULL COMMENT '课程名称，如数据结构、数据库原理',
    course_type TINYINT NOT NULL DEFAULT 1 COMMENT '课程类型：1-必修，2-选修，3-公共课，4-实践课',
    credit DECIMAL(3,1) NOT NULL COMMENT '课程学分，如2.0、3.5，用于绩点计算',
    total_hours SMALLINT NOT NULL COMMENT '总学时，表示课程教学总课时',
    exam_type TINYINT NOT NULL DEFAULT 1 COMMENT '考核方式：1-考试，2-考查，3-论文，4-项目',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '课程状态：0-停用，1-启用',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录课程数据创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录课程数据最后修改时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_course_code (course_code),
    KEY idx_course_department_id (department_id),
    KEY idx_course_name (course_name),
    KEY idx_course_type (course_type),
    CONSTRAINT fk_course_department FOREIGN KEY (department_id) REFERENCES department (id),
    CONSTRAINT chk_course_type CHECK (course_type IN (1, 2, 3, 4)),
    CONSTRAINT chk_course_credit CHECK (credit > 0 AND credit <= 20),
    CONSTRAINT chk_course_total_hours CHECK (total_hours > 0),
    CONSTRAINT chk_course_exam_type CHECK (exam_type IN (1, 2, 3, 4)),
    CONSTRAINT chk_course_status CHECK (status IN (0, 1)),
    CONSTRAINT chk_course_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='课程表，维护课程基础信息和学分学时信息';

CREATE TABLE teaching_task (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID，教学任务唯一标识',
    course_id BIGINT UNSIGNED NOT NULL COMMENT '课程ID，关联course.id，表示本次教学任务对应课程',
    teacher_id BIGINT UNSIGNED NOT NULL COMMENT '任课教师ID，关联teacher.id，表示负责授课教师',
    class_id BIGINT UNSIGNED NOT NULL COMMENT '授课班级ID，关联class_info.id，表示本次授课面向的班级',
    academic_year VARCHAR(9) NOT NULL COMMENT '学年，如2024-2025，用于区分教学年度',
    semester TINYINT NOT NULL COMMENT '学期：1-第一学期，2-第二学期，3-小学期',
    max_score DECIMAL(5,2) NOT NULL DEFAULT 100.00 COMMENT '课程满分，默认100分，用于成绩校验',
    usual_score_ratio DECIMAL(5,2) NOT NULL DEFAULT 30.00 COMMENT '平时成绩占比百分数，如30.00表示30%',
    exam_score_ratio DECIMAL(5,2) NOT NULL DEFAULT 70.00 COMMENT '考试成绩占比百分数，如70.00表示70%',
    task_status TINYINT NOT NULL DEFAULT 1 COMMENT '教学任务状态：0-未开始，1-进行中，2-已结课，3-已归档',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录教学任务创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录教学任务最后修改时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_teaching_task_unique (course_id, teacher_id, class_id, academic_year, semester),
    KEY idx_teaching_task_teacher_id (teacher_id),
    KEY idx_teaching_task_class_id (class_id),
    KEY idx_teaching_task_year_semester (academic_year, semester),
    KEY idx_teaching_task_status (task_status),
    CONSTRAINT fk_teaching_task_course FOREIGN KEY (course_id) REFERENCES course (id),
    CONSTRAINT fk_teaching_task_teacher FOREIGN KEY (teacher_id) REFERENCES teacher (id),
    CONSTRAINT fk_teaching_task_class FOREIGN KEY (class_id) REFERENCES class_info (id),
    CONSTRAINT chk_teaching_task_semester CHECK (semester IN (1, 2, 3)),
    CONSTRAINT chk_teaching_task_max_score CHECK (max_score > 0),
    CONSTRAINT chk_teaching_task_ratio CHECK (usual_score_ratio >= 0 AND exam_score_ratio >= 0 AND usual_score_ratio + exam_score_ratio = 100.00),
    CONSTRAINT chk_teaching_task_status CHECK (task_status IN (0, 1, 2, 3)),
    CONSTRAINT chk_teaching_task_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='教学任务表，维护课程、教师、班级、学年学期之间的授课关系';

CREATE TABLE student_score (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID，学生成绩记录唯一标识',
    teaching_task_id BIGINT UNSIGNED NOT NULL COMMENT '教学任务ID，关联teaching_task.id，表示成绩所属课程教学任务',
    student_id BIGINT UNSIGNED NOT NULL COMMENT '学生ID，关联student.id，表示成绩所属学生',
    usual_score DECIMAL(5,2) DEFAULT NULL COMMENT '平时成绩，允许为空，录入后参与总评计算',
    exam_score DECIMAL(5,2) DEFAULT NULL COMMENT '期末或考试成绩，允许为空，录入后参与总评计算',
    total_score DECIMAL(5,2) DEFAULT NULL COMMENT '总评成绩，可由平时成绩和考试成绩按比例计算得到',
    grade_point DECIMAL(3,2) DEFAULT NULL COMMENT '绩点，如4.00、3.50，用于学业评价',
    pass_flag TINYINT DEFAULT NULL COMMENT '是否通过：0-未通过，1-通过；总评成绩为空时可为空',
    score_status TINYINT NOT NULL DEFAULT 0 COMMENT '成绩状态：0-未录入，1-已保存，2-已提交，3-已审核',
    submit_time DATETIME DEFAULT NULL COMMENT '提交时间，教师提交成绩时记录',
    audit_time DATETIME DEFAULT NULL COMMENT '审核时间，管理员或教务审核成绩时记录',
    audit_user_id BIGINT UNSIGNED DEFAULT NULL COMMENT '审核用户ID，关联sys_user.id，记录执行审核的用户',
    remark VARCHAR(255) DEFAULT NULL COMMENT '成绩备注，如缓考、缺考、作弊、补考说明',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录成绩数据创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录成绩数据最后修改时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0-未删除，1-已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_student_score_task_student (teaching_task_id, student_id),
    KEY idx_student_score_student_id (student_id),
    KEY idx_student_score_status (score_status),
    KEY idx_student_score_audit_user_id (audit_user_id),
    CONSTRAINT fk_student_score_task FOREIGN KEY (teaching_task_id) REFERENCES teaching_task (id),
    CONSTRAINT fk_student_score_student FOREIGN KEY (student_id) REFERENCES student (id),
    CONSTRAINT fk_student_score_audit_user FOREIGN KEY (audit_user_id) REFERENCES sys_user (id),
    CONSTRAINT chk_student_score_usual CHECK (usual_score IS NULL OR usual_score BETWEEN 0 AND 100),
    CONSTRAINT chk_student_score_exam CHECK (exam_score IS NULL OR exam_score BETWEEN 0 AND 100),
    CONSTRAINT chk_student_score_total CHECK (total_score IS NULL OR total_score BETWEEN 0 AND 100),
    CONSTRAINT chk_student_score_point CHECK (grade_point IS NULL OR grade_point BETWEEN 0 AND 5),
    CONSTRAINT chk_student_score_pass CHECK (pass_flag IS NULL OR pass_flag IN (0, 1)),
    CONSTRAINT chk_student_score_status CHECK (score_status IN (0, 1, 2, 3)),
    CONSTRAINT chk_student_score_deleted CHECK (is_deleted IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='学生成绩表，记录学生在具体教学任务中的成绩明细、审核状态和绩点信息';

INSERT INTO sys_role (role_code, role_name, role_sort, status, remark) VALUES
('ADMIN', '系统管理员', 1, 1, '负责系统用户、基础数据和成绩审核管理'),
('TEACHER', '任课教师', 2, 1, '负责查看授课任务并录入、提交学生成绩'),
('STUDENT', '学生', 3, 1, '负责查询个人课程成绩和学业情况');

SET FOREIGN_KEY_CHECKS = 1;
