SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS `answer_record`;
DROP TABLE IF EXISTS `exam_record`;
DROP TABLE IF EXISTS `exam_student`;
DROP TABLE IF EXISTS `exam`;
DROP TABLE IF EXISTS `exam_paper_question`;
DROP TABLE IF EXISTS `exam_paper`;
DROP TABLE IF EXISTS `question_option`;
DROP TABLE IF EXISTS `question`;
DROP TABLE IF EXISTS `subject`;
DROP TABLE IF EXISTS `student_class`;
DROP TABLE IF EXISTS `sys_user`;

SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE `sys_user` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '用户主键ID，自增唯一标识',
  `username` VARCHAR(50) NOT NULL COMMENT '登录账号，全系统唯一，用于登录认证',
  `password` VARCHAR(100) NOT NULL COMMENT '登录密码密文，建议存储BCrypt加密后的密码',
  `real_name` VARCHAR(50) NOT NULL COMMENT '用户真实姓名，用于考试展示和成绩统计',
  `gender` TINYINT NOT NULL DEFAULT 0 COMMENT '性别：0未知，1男，2女',
  `phone` VARCHAR(20) DEFAULT NULL COMMENT '手机号，用于联系用户和找回密码',
  `email` VARCHAR(100) DEFAULT NULL COMMENT '邮箱地址，用于通知和账号绑定',
  `role_type` TINYINT NOT NULL COMMENT '用户角色类型：1管理员，2教师，3学生',
  `class_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '所属班级ID，仅学生用户必填，关联student_class.id',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '账号状态：0禁用，1启用',
  `last_login_time` DATETIME DEFAULT NULL COMMENT '最近一次登录时间，用于审计和安全分析',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录数据首次写入时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录数据最后一次修改时间',
  `is_deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_sys_user_username` (`username`),
  UNIQUE KEY `uk_sys_user_phone` (`phone`),
  KEY `idx_sys_user_class_id` (`class_id`),
  KEY `idx_sys_user_role_type` (`role_type`),
  KEY `idx_sys_user_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='系统用户表，存储管理员、教师、学生等登录主体信息';

CREATE TABLE `student_class` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '班级主键ID，自增唯一标识',
  `class_name` VARCHAR(100) NOT NULL COMMENT '班级名称，例如软件工程2101班',
  `grade_year` SMALLINT UNSIGNED NOT NULL COMMENT '入学年份或年级年份，例如2021',
  `major_name` VARCHAR(100) NOT NULL COMMENT '专业名称，例如软件工程、计算机科学与技术',
  `college_name` VARCHAR(100) DEFAULT NULL COMMENT '学院名称，例如计算机学院',
  `head_teacher_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '班主任或负责教师ID，关联sys_user.id',
  `remark` VARCHAR(255) DEFAULT NULL COMMENT '班级备注信息，用于补充说明',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录数据首次写入时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录数据最后一次修改时间',
  `is_deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_student_class_name_year` (`class_name`, `grade_year`),
  KEY `idx_student_class_head_teacher_id` (`head_teacher_id`),
  KEY `idx_student_class_grade_year` (`grade_year`),
  CONSTRAINT `fk_student_class_head_teacher` FOREIGN KEY (`head_teacher_id`) REFERENCES `sys_user` (`id`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='学生班级表，存储学生所属行政班级信息';

ALTER TABLE `sys_user`
  ADD CONSTRAINT `fk_sys_user_class` FOREIGN KEY (`class_id`) REFERENCES `student_class` (`id`) ON DELETE SET NULL ON UPDATE CASCADE;

CREATE TABLE `subject` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '科目主键ID，自增唯一标识',
  `subject_name` VARCHAR(100) NOT NULL COMMENT '科目名称，例如Java程序设计、数据库原理',
  `subject_code` VARCHAR(50) NOT NULL COMMENT '科目编码，全系统唯一，用于业务检索和导入',
  `description` VARCHAR(500) DEFAULT NULL COMMENT '科目描述，说明课程范围和考试内容',
  `creator_id` BIGINT UNSIGNED NOT NULL COMMENT '创建人用户ID，通常为教师或管理员，关联sys_user.id',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '科目状态：0停用，1启用',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录数据首次写入时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录数据最后一次修改时间',
  `is_deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_subject_code` (`subject_code`),
  KEY `idx_subject_creator_id` (`creator_id`),
  KEY `idx_subject_status` (`status`),
  CONSTRAINT `fk_subject_creator` FOREIGN KEY (`creator_id`) REFERENCES `sys_user` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='考试科目表，存储题库和试卷归属的课程科目信息';

CREATE TABLE `question` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '题目主键ID，自增唯一标识',
  `subject_id` BIGINT UNSIGNED NOT NULL COMMENT '所属科目ID，关联subject.id',
  `creator_id` BIGINT UNSIGNED NOT NULL COMMENT '出题人用户ID，关联sys_user.id',
  `question_type` TINYINT NOT NULL COMMENT '题型：1单选题，2多选题，3判断题，4填空题，5简答题',
  `difficulty` TINYINT NOT NULL DEFAULT 2 COMMENT '难度等级：1简单，2中等，3困难',
  `title` VARCHAR(1000) NOT NULL COMMENT '题干内容，存储题目的完整描述',
  `analysis` VARCHAR(1000) DEFAULT NULL COMMENT '题目解析，用于考试结束后查看答案说明',
  `answer_text` VARCHAR(1000) DEFAULT NULL COMMENT '标准答案文本，主观题、判断题、填空题可直接使用；选择题可存储正确选项标识',
  `score` DECIMAL(6,2) NOT NULL DEFAULT 0.00 COMMENT '题目默认分值，组卷时可被试卷题目分值覆盖',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '题目状态：0停用，1启用',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录数据首次写入时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录数据最后一次修改时间',
  `is_deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (`id`),
  KEY `idx_question_subject_id` (`subject_id`),
  KEY `idx_question_creator_id` (`creator_id`),
  KEY `idx_question_type` (`question_type`),
  KEY `idx_question_difficulty` (`difficulty`),
  KEY `idx_question_status` (`status`),
  CONSTRAINT `fk_question_subject` FOREIGN KEY (`subject_id`) REFERENCES `subject` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_question_creator` FOREIGN KEY (`creator_id`) REFERENCES `sys_user` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='题库题目表，存储各科目的题干、答案、难度和题型信息';

CREATE TABLE `question_option` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '题目选项主键ID，自增唯一标识',
  `question_id` BIGINT UNSIGNED NOT NULL COMMENT '所属题目ID，关联question.id',
  `option_label` VARCHAR(10) NOT NULL COMMENT '选项标识，例如A、B、C、D',
  `option_content` VARCHAR(1000) NOT NULL COMMENT '选项内容，存储选择题的具体候选答案',
  `is_correct` TINYINT NOT NULL DEFAULT 0 COMMENT '是否正确答案：0否，1是；多选题可存在多个正确选项',
  `sort_order` INT NOT NULL DEFAULT 1 COMMENT '选项排序号，数值越小展示越靠前',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录数据首次写入时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录数据最后一次修改时间',
  `is_deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_question_option_label` (`question_id`, `option_label`),
  KEY `idx_question_option_question_id` (`question_id`),
  KEY `idx_question_option_sort_order` (`sort_order`),
  CONSTRAINT `fk_question_option_question` FOREIGN KEY (`question_id`) REFERENCES `question` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='题目选项表，存储单选题和多选题的候选答案信息';

CREATE TABLE `exam_paper` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '试卷主键ID，自增唯一标识',
  `paper_name` VARCHAR(200) NOT NULL COMMENT '试卷名称，例如Java程序设计期末考试A卷',
  `subject_id` BIGINT UNSIGNED NOT NULL COMMENT '所属科目ID，关联subject.id',
  `creator_id` BIGINT UNSIGNED NOT NULL COMMENT '创建试卷的教师或管理员ID，关联sys_user.id',
  `total_score` DECIMAL(7,2) NOT NULL DEFAULT 0.00 COMMENT '试卷总分，由试卷题目分值汇总得到',
  `pass_score` DECIMAL(7,2) NOT NULL DEFAULT 60.00 COMMENT '及格分数，用于成绩判定',
  `question_count` INT NOT NULL DEFAULT 0 COMMENT '试卷题目数量，由试卷题目关联记录统计得到',
  `paper_type` TINYINT NOT NULL DEFAULT 1 COMMENT '试卷类型：1固定试卷，2随机试卷',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '试卷状态：0停用，1启用',
  `description` VARCHAR(500) DEFAULT NULL COMMENT '试卷说明，用于描述适用范围和组卷规则',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录数据首次写入时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录数据最后一次修改时间',
  `is_deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (`id`),
  KEY `idx_exam_paper_subject_id` (`subject_id`),
  KEY `idx_exam_paper_creator_id` (`creator_id`),
  KEY `idx_exam_paper_status` (`status`),
  CONSTRAINT `fk_exam_paper_subject` FOREIGN KEY (`subject_id`) REFERENCES `subject` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_exam_paper_creator` FOREIGN KEY (`creator_id`) REFERENCES `sys_user` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='考试试卷表，存储试卷基本信息、总分、及格分和状态';

CREATE TABLE `exam_paper_question` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '试卷题目关联主键ID，自增唯一标识',
  `paper_id` BIGINT UNSIGNED NOT NULL COMMENT '试卷ID，关联exam_paper.id',
  `question_id` BIGINT UNSIGNED NOT NULL COMMENT '题目ID，关联question.id',
  `question_score` DECIMAL(6,2) NOT NULL COMMENT '该题在当前试卷中的分值',
  `sort_order` INT NOT NULL DEFAULT 1 COMMENT '题目在试卷中的排序号，数值越小越靠前',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录数据首次写入时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录数据最后一次修改时间',
  `is_deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_exam_paper_question` (`paper_id`, `question_id`),
  KEY `idx_exam_paper_question_paper_id` (`paper_id`),
  KEY `idx_exam_paper_question_question_id` (`question_id`),
  KEY `idx_exam_paper_question_sort_order` (`sort_order`),
  CONSTRAINT `fk_exam_paper_question_paper` FOREIGN KEY (`paper_id`) REFERENCES `exam_paper` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_exam_paper_question_question` FOREIGN KEY (`question_id`) REFERENCES `question` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='试卷题目关联表，维护试卷包含的题目、分值和排序';

CREATE TABLE `exam` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '考试主键ID，自增唯一标识',
  `exam_name` VARCHAR(200) NOT NULL COMMENT '考试名称，例如Java程序设计期末考试',
  `paper_id` BIGINT UNSIGNED NOT NULL COMMENT '考试使用的试卷ID，关联exam_paper.id',
  `subject_id` BIGINT UNSIGNED NOT NULL COMMENT '考试所属科目ID，关联subject.id，便于按科目统计',
  `creator_id` BIGINT UNSIGNED NOT NULL COMMENT '发布考试的教师或管理员ID，关联sys_user.id',
  `start_time` DATETIME NOT NULL COMMENT '考试开始时间，学生只能在该时间之后进入考试',
  `end_time` DATETIME NOT NULL COMMENT '考试结束时间，学生超过该时间不能继续提交',
  `duration_minutes` INT NOT NULL COMMENT '考试时长，单位分钟，用于前端倒计时和自动交卷',
  `allow_submit_times` INT NOT NULL DEFAULT 1 COMMENT '允许提交次数，默认1次',
  `status` TINYINT NOT NULL DEFAULT 0 COMMENT '考试状态：0未发布，1已发布，2已结束',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '考试备注或注意事项，展示给学生查看',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录数据首次写入时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录数据最后一次修改时间',
  `is_deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (`id`),
  KEY `idx_exam_paper_id` (`paper_id`),
  KEY `idx_exam_subject_id` (`subject_id`),
  KEY `idx_exam_creator_id` (`creator_id`),
  KEY `idx_exam_time` (`start_time`, `end_time`),
  KEY `idx_exam_status` (`status`),
  CONSTRAINT `fk_exam_paper` FOREIGN KEY (`paper_id`) REFERENCES `exam_paper` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_exam_subject` FOREIGN KEY (`subject_id`) REFERENCES `subject` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_exam_creator` FOREIGN KEY (`creator_id`) REFERENCES `sys_user` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='考试发布表，存储一次考试的时间、试卷、发布人和状态';

CREATE TABLE `exam_student` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '考试考生关联主键ID，自增唯一标识',
  `exam_id` BIGINT UNSIGNED NOT NULL COMMENT '考试ID，关联exam.id',
  `student_id` BIGINT UNSIGNED NOT NULL COMMENT '学生用户ID，关联sys_user.id',
  `class_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '学生考试时所属班级ID，关联student_class.id，用于历史统计',
  `assign_type` TINYINT NOT NULL DEFAULT 1 COMMENT '分配方式：1按班级分配，2按学生单独分配',
  `status` TINYINT NOT NULL DEFAULT 0 COMMENT '考试参与状态：0未开始，1考试中，2已交卷，3缺考',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录数据首次写入时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录数据最后一次修改时间',
  `is_deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_exam_student` (`exam_id`, `student_id`),
  KEY `idx_exam_student_exam_id` (`exam_id`),
  KEY `idx_exam_student_student_id` (`student_id`),
  KEY `idx_exam_student_class_id` (`class_id`),
  KEY `idx_exam_student_status` (`status`),
  CONSTRAINT `fk_exam_student_exam` FOREIGN KEY (`exam_id`) REFERENCES `exam` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_exam_student_student` FOREIGN KEY (`student_id`) REFERENCES `sys_user` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_exam_student_class` FOREIGN KEY (`class_id`) REFERENCES `student_class` (`id`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='考试考生表，维护考试与学生之间的可参加关系';

CREATE TABLE `exam_record` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '考试记录主键ID，自增唯一标识',
  `exam_id` BIGINT UNSIGNED NOT NULL COMMENT '考试ID，关联exam.id',
  `student_id` BIGINT UNSIGNED NOT NULL COMMENT '学生用户ID，关联sys_user.id',
  `paper_id` BIGINT UNSIGNED NOT NULL COMMENT '试卷ID，关联exam_paper.id，记录学生作答时使用的试卷',
  `start_time` DATETIME NOT NULL COMMENT '学生实际开始考试时间',
  `submit_time` DATETIME DEFAULT NULL COMMENT '学生实际提交试卷时间，未提交时为空',
  `used_seconds` INT NOT NULL DEFAULT 0 COMMENT '实际用时，单位秒，用于统计答题效率',
  `objective_score` DECIMAL(7,2) NOT NULL DEFAULT 0.00 COMMENT '客观题得分，系统自动判分结果',
  `subjective_score` DECIMAL(7,2) NOT NULL DEFAULT 0.00 COMMENT '主观题得分，教师批阅结果',
  `total_score` DECIMAL(7,2) NOT NULL DEFAULT 0.00 COMMENT '最终总分，等于客观题得分加主观题得分',
  `is_passed` TINYINT NOT NULL DEFAULT 0 COMMENT '是否通过：0未通过，1通过，根据及格分计算',
  `record_status` TINYINT NOT NULL DEFAULT 0 COMMENT '记录状态：0考试中，1已提交待批阅，2已完成批阅，3已作废',
  `client_ip` VARCHAR(50) DEFAULT NULL COMMENT '考试客户端IP地址，用于异常行为追踪',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录数据首次写入时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录数据最后一次修改时间',
  `is_deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (`id`),
  KEY `idx_exam_record_exam_id` (`exam_id`),
  KEY `idx_exam_record_student_id` (`student_id`),
  KEY `idx_exam_record_paper_id` (`paper_id`),
  KEY `idx_exam_record_status` (`record_status`),
  KEY `idx_exam_record_submit_time` (`submit_time`),
  CONSTRAINT `fk_exam_record_exam` FOREIGN KEY (`exam_id`) REFERENCES `exam` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_exam_record_student` FOREIGN KEY (`student_id`) REFERENCES `sys_user` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_exam_record_paper` FOREIGN KEY (`paper_id`) REFERENCES `exam_paper` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='学生考试记录表，存储学生一次考试的开始、提交、得分和状态';

CREATE TABLE `answer_record` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '答题记录主键ID，自增唯一标识',
  `exam_record_id` BIGINT UNSIGNED NOT NULL COMMENT '考试记录ID，关联exam_record.id',
  `exam_id` BIGINT UNSIGNED NOT NULL COMMENT '考试ID，冗余关联exam.id，便于按考试快速统计答题情况',
  `student_id` BIGINT UNSIGNED NOT NULL COMMENT '学生用户ID，冗余关联sys_user.id，便于查询学生答题明细',
  `question_id` BIGINT UNSIGNED NOT NULL COMMENT '题目ID，关联question.id',
  `question_type` TINYINT NOT NULL COMMENT '答题时题型快照：1单选题，2多选题，3判断题，4填空题，5简答题',
  `answer_content` VARCHAR(2000) DEFAULT NULL COMMENT '学生作答内容，选择题存储选项标识，主观题存储文本答案',
  `standard_answer` VARCHAR(1000) DEFAULT NULL COMMENT '标准答案快照，用于考试结束后判分和复核',
  `question_score` DECIMAL(6,2) NOT NULL DEFAULT 0.00 COMMENT '本题满分，来源于试卷题目分值快照',
  `get_score` DECIMAL(6,2) NOT NULL DEFAULT 0.00 COMMENT '学生本题实际得分',
  `is_correct` TINYINT DEFAULT NULL COMMENT '是否答对：0错误，1正确，主观题未批阅时可为空',
  `judge_status` TINYINT NOT NULL DEFAULT 0 COMMENT '判题状态：0未判题，1系统已判题，2教师已批阅',
  `teacher_comment` VARCHAR(500) DEFAULT NULL COMMENT '教师批阅评语，主要用于主观题反馈',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间，记录数据首次写入时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间，记录数据最后一次修改时间',
  `is_deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_answer_record_question` (`exam_record_id`, `question_id`),
  KEY `idx_answer_record_exam_record_id` (`exam_record_id`),
  KEY `idx_answer_record_exam_id` (`exam_id`),
  KEY `idx_answer_record_student_id` (`student_id`),
  KEY `idx_answer_record_question_id` (`question_id`),
  KEY `idx_answer_record_judge_status` (`judge_status`),
  CONSTRAINT `fk_answer_record_exam_record` FOREIGN KEY (`exam_record_id`) REFERENCES `exam_record` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_answer_record_exam` FOREIGN KEY (`exam_id`) REFERENCES `exam` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_answer_record_student` FOREIGN KEY (`student_id`) REFERENCES `sys_user` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_answer_record_question` FOREIGN KEY (`question_id`) REFERENCES `question` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='学生答题记录表，存储每道题的作答内容、得分和判题状态';
