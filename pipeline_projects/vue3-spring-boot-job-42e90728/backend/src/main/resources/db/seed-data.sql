SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

INSERT INTO `student_class` (`id`, `class_name`, `grade_year`, `major_name`, `college_name`, `head_teacher_id`, `remark`, `is_deleted`) VALUES
(1, '软件工程2101班', 2021, '软件工程', '计算机学院', NULL, '在线考试系统演示班级', 0),
(2, '计算机科学2202班', 2022, '计算机科学与技术', '计算机学院', NULL, '用于考试分配演示', 0)
ON DUPLICATE KEY UPDATE
  `class_name` = VALUES(`class_name`),
  `grade_year` = VALUES(`grade_year`),
  `major_name` = VALUES(`major_name`),
  `college_name` = VALUES(`college_name`),
  `remark` = VALUES(`remark`),
  `is_deleted` = VALUES(`is_deleted`);

INSERT INTO `sys_user` (`id`, `username`, `password`, `real_name`, `gender`, `phone`, `email`, `role_type`, `class_id`, `status`, `is_deleted`) VALUES
(1, 'admin', '123456', '系统管理员', 0, '13800000001', 'admin@example.com', 1, NULL, 1, 0),
(2, 'teacher_zhang', '123456', '张老师', 1, '13800000002', 'teacher.zhang@example.com', 2, NULL, 1, 0),
(3, 'student_li', '123456', '李同学', 1, '13800000003', 'student.li@example.com', 3, 1, 1, 0),
(4, 'student_wang', '123456', '王同学', 2, '13800000004', 'student.wang@example.com', 3, 2, 1, 0)
ON DUPLICATE KEY UPDATE
  `username` = VALUES(`username`),
  `password` = VALUES(`password`),
  `real_name` = VALUES(`real_name`),
  `gender` = VALUES(`gender`),
  `phone` = VALUES(`phone`),
  `email` = VALUES(`email`),
  `role_type` = VALUES(`role_type`),
  `class_id` = VALUES(`class_id`),
  `status` = VALUES(`status`),
  `is_deleted` = VALUES(`is_deleted`);

UPDATE `student_class` SET `head_teacher_id` = 2 WHERE `id` IN (1, 2);

INSERT INTO `subject` (`id`, `subject_name`, `subject_code`, `description`, `creator_id`, `status`, `is_deleted`) VALUES
(1, 'Java程序设计', 'JAVA101', '面向对象基础、集合框架、异常处理与综合编程能力考核', 2, 1, 0),
(2, '数据库原理', 'DB202', '关系模型、SQL查询、事务与索引基础考核', 2, 1, 0)
ON DUPLICATE KEY UPDATE
  `subject_name` = VALUES(`subject_name`),
  `subject_code` = VALUES(`subject_code`),
  `description` = VALUES(`description`),
  `creator_id` = VALUES(`creator_id`),
  `status` = VALUES(`status`),
  `is_deleted` = VALUES(`is_deleted`);

INSERT INTO `question` (`id`, `subject_id`, `creator_id`, `question_type`, `difficulty`, `title`, `analysis`, `answer_text`, `score`, `status`, `is_deleted`) VALUES
(1, 1, 2, 1, 1, 'Java中用于定义类的关键字是哪个？', 'class 用于声明一个类。', 'A', 5.00, 1, 0),
(2, 1, 2, 1, 2, '下列哪个集合实现类允许键值对存储？', 'HashMap 以 key-value 形式存储数据。', 'C', 5.00, 1, 0),
(3, 2, 2, 3, 1, '事务的原子性表示事务中的操作要么全部成功，要么全部失败。', '原子性是 ACID 的核心特征之一。', '正确', 5.00, 1, 0)
ON DUPLICATE KEY UPDATE
  `subject_id` = VALUES(`subject_id`),
  `creator_id` = VALUES(`creator_id`),
  `question_type` = VALUES(`question_type`),
  `difficulty` = VALUES(`difficulty`),
  `title` = VALUES(`title`),
  `analysis` = VALUES(`analysis`),
  `answer_text` = VALUES(`answer_text`),
  `score` = VALUES(`score`),
  `status` = VALUES(`status`),
  `is_deleted` = VALUES(`is_deleted`);

INSERT INTO `question_option` (`id`, `question_id`, `option_label`, `option_content`, `is_correct`, `sort_order`, `is_deleted`) VALUES
(1, 1, 'A', 'class', 1, 1, 0),
(2, 1, 'B', 'interface', 0, 2, 0),
(3, 1, 'C', 'package', 0, 3, 0),
(4, 1, 'D', 'import', 0, 4, 0),
(5, 2, 'A', 'ArrayList', 0, 1, 0),
(6, 2, 'B', 'HashSet', 0, 2, 0),
(7, 2, 'C', 'HashMap', 1, 3, 0),
(8, 2, 'D', 'LinkedList', 0, 4, 0)
ON DUPLICATE KEY UPDATE
  `question_id` = VALUES(`question_id`),
  `option_label` = VALUES(`option_label`),
  `option_content` = VALUES(`option_content`),
  `is_correct` = VALUES(`is_correct`),
  `sort_order` = VALUES(`sort_order`),
  `is_deleted` = VALUES(`is_deleted`);

INSERT INTO `exam_paper` (`id`, `paper_name`, `subject_id`, `creator_id`, `total_score`, `pass_score`, `question_count`, `paper_type`, `status`, `description`, `is_deleted`) VALUES
(1, 'Java程序设计阶段测试A卷', 1, 2, 10.00, 6.00, 2, 1, 1, '用于在线考试系统 CRUD 联调和演示', 0),
(2, '数据库原理基础测试A卷', 2, 2, 5.00, 3.00, 1, 1, 1, '用于数据库基础知识演示', 0)
ON DUPLICATE KEY UPDATE
  `paper_name` = VALUES(`paper_name`),
  `subject_id` = VALUES(`subject_id`),
  `creator_id` = VALUES(`creator_id`),
  `total_score` = VALUES(`total_score`),
  `pass_score` = VALUES(`pass_score`),
  `question_count` = VALUES(`question_count`),
  `paper_type` = VALUES(`paper_type`),
  `status` = VALUES(`status`),
  `description` = VALUES(`description`),
  `is_deleted` = VALUES(`is_deleted`);

INSERT INTO `exam_paper_question` (`id`, `paper_id`, `question_id`, `question_score`, `sort_order`, `is_deleted`) VALUES
(1, 1, 1, 5.00, 1, 0),
(2, 1, 2, 5.00, 2, 0),
(3, 2, 3, 5.00, 1, 0)
ON DUPLICATE KEY UPDATE
  `paper_id` = VALUES(`paper_id`),
  `question_id` = VALUES(`question_id`),
  `question_score` = VALUES(`question_score`),
  `sort_order` = VALUES(`sort_order`),
  `is_deleted` = VALUES(`is_deleted`);

INSERT INTO `exam` (`id`, `exam_name`, `paper_id`, `subject_id`, `creator_id`, `start_time`, `end_time`, `duration_minutes`, `allow_submit_times`, `status`, `remark`, `is_deleted`) VALUES
(1, 'Java程序设计期中考试', 1, 1, 2, '2026-06-10 09:00:00', '2026-06-10 10:30:00', 90, 1, 1, '请按时参加考试，提交后不可修改', 0),
(2, '数据库原理随堂测验', 2, 2, 2, '2026-06-11 14:00:00', '2026-06-11 14:45:00', 45, 1, 0, '用于课堂练习', 0)
ON DUPLICATE KEY UPDATE
  `exam_name` = VALUES(`exam_name`),
  `paper_id` = VALUES(`paper_id`),
  `subject_id` = VALUES(`subject_id`),
  `creator_id` = VALUES(`creator_id`),
  `start_time` = VALUES(`start_time`),
  `end_time` = VALUES(`end_time`),
  `duration_minutes` = VALUES(`duration_minutes`),
  `allow_submit_times` = VALUES(`allow_submit_times`),
  `status` = VALUES(`status`),
  `remark` = VALUES(`remark`),
  `is_deleted` = VALUES(`is_deleted`);

INSERT INTO `exam_student` (`id`, `exam_id`, `student_id`, `class_id`, `assign_type`, `status`, `is_deleted`) VALUES
(1, 1, 3, 1, 1, 0, 0),
(2, 1, 4, 2, 1, 0, 0),
(3, 2, 3, 1, 2, 0, 0)
ON DUPLICATE KEY UPDATE
  `exam_id` = VALUES(`exam_id`),
  `student_id` = VALUES(`student_id`),
  `class_id` = VALUES(`class_id`),
  `assign_type` = VALUES(`assign_type`),
  `status` = VALUES(`status`),
  `is_deleted` = VALUES(`is_deleted`);

INSERT INTO `exam_record` (`id`, `exam_id`, `student_id`, `paper_id`, `start_time`, `submit_time`, `used_seconds`, `objective_score`, `subjective_score`, `total_score`, `is_passed`, `record_status`, `client_ip`, `is_deleted`) VALUES
(1, 1, 3, 1, '2026-06-10 09:02:00', '2026-06-10 09:48:00', 2760, 10.00, 0.00, 10.00, 1, 2, '127.0.0.1', 0)
ON DUPLICATE KEY UPDATE
  `exam_id` = VALUES(`exam_id`),
  `student_id` = VALUES(`student_id`),
  `paper_id` = VALUES(`paper_id`),
  `start_time` = VALUES(`start_time`),
  `submit_time` = VALUES(`submit_time`),
  `used_seconds` = VALUES(`used_seconds`),
  `objective_score` = VALUES(`objective_score`),
  `subjective_score` = VALUES(`subjective_score`),
  `total_score` = VALUES(`total_score`),
  `is_passed` = VALUES(`is_passed`),
  `record_status` = VALUES(`record_status`),
  `client_ip` = VALUES(`client_ip`),
  `is_deleted` = VALUES(`is_deleted`);

INSERT INTO `answer_record` (`id`, `exam_record_id`, `exam_id`, `student_id`, `question_id`, `question_type`, `answer_content`, `standard_answer`, `question_score`, `get_score`, `is_correct`, `judge_status`, `teacher_comment`, `is_deleted`) VALUES
(1, 1, 1, 3, 1, 1, 'A', 'A', 5.00, 5.00, 1, 1, '系统自动判分正确', 0),
(2, 1, 1, 3, 2, 1, 'C', 'C', 5.00, 5.00, 1, 1, '系统自动判分正确', 0)
ON DUPLICATE KEY UPDATE
  `exam_record_id` = VALUES(`exam_record_id`),
  `exam_id` = VALUES(`exam_id`),
  `student_id` = VALUES(`student_id`),
  `question_id` = VALUES(`question_id`),
  `question_type` = VALUES(`question_type`),
  `answer_content` = VALUES(`answer_content`),
  `standard_answer` = VALUES(`standard_answer`),
  `question_score` = VALUES(`question_score`),
  `get_score` = VALUES(`get_score`),
  `is_correct` = VALUES(`is_correct`),
  `judge_status` = VALUES(`judge_status`),
  `teacher_comment` = VALUES(`teacher_comment`),
  `is_deleted` = VALUES(`is_deleted`);

SET FOREIGN_KEY_CHECKS = 1;
