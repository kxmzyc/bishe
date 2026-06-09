SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

DROP DATABASE IF EXISTS campus_forum;
CREATE DATABASE campus_forum DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE campus_forum;

DROP TABLE IF EXISTS forum_notification;
DROP TABLE IF EXISTS forum_report;
DROP TABLE IF EXISTS user_follow;
DROP TABLE IF EXISTS post_favorite;
DROP TABLE IF EXISTS comment_like;
DROP TABLE IF EXISTS post_like;
DROP TABLE IF EXISTS forum_comment;
DROP TABLE IF EXISTS forum_post;
DROP TABLE IF EXISTS forum_category;
DROP TABLE IF EXISTS campus_user;

CREATE TABLE campus_user (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '用户主键ID，系统内部唯一标识',
    username VARCHAR(50) NOT NULL COMMENT '登录用户名，要求全系统唯一，支持学号或自定义账号',
    password_hash VARCHAR(100) NOT NULL COMMENT '用户密码加密后的哈希值，不存储明文密码',
    nickname VARCHAR(50) NOT NULL COMMENT '用户昵称，用于论坛页面展示',
    avatar_url VARCHAR(255) DEFAULT NULL COMMENT '用户头像图片访问地址，可为空',
    email VARCHAR(100) DEFAULT NULL COMMENT '用户邮箱，用于账号绑定、通知和找回密码',
    mobile VARCHAR(20) DEFAULT NULL COMMENT '用户手机号，用于账号绑定或安全验证',
    student_no VARCHAR(30) DEFAULT NULL COMMENT '学生学号或教职工工号，用于校园身份识别',
    real_name VARCHAR(50) DEFAULT NULL COMMENT '真实姓名，用于后台审核和校园身份核验',
    gender TINYINT NOT NULL DEFAULT 0 COMMENT '性别：0未知，1男，2女',
    user_type TINYINT NOT NULL DEFAULT 1 COMMENT '用户类型：1学生，2教师，3管理员',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '账号状态：0禁用，1正常，2待审核',
    bio VARCHAR(255) DEFAULT NULL COMMENT '个人简介，用于展示用户的个性签名或自我介绍',
    last_login_time DATETIME(3) DEFAULT NULL COMMENT '最近一次登录时间，用于安全审计和活跃度统计',
    last_login_ip VARCHAR(45) DEFAULT NULL COMMENT '最近一次登录IP地址，兼容IPv4和IPv6',
    create_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间，记录数据首次写入时间',
    update_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间，记录数据最近一次修改时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_campus_user_username (username),
    UNIQUE KEY uk_campus_user_email (email),
    UNIQUE KEY uk_campus_user_mobile (mobile),
    UNIQUE KEY uk_campus_user_student_no (student_no),
    KEY idx_campus_user_status (status),
    KEY idx_campus_user_user_type (user_type),
    KEY idx_campus_user_create_time (create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='校园论坛用户表，存储学生、教师和管理员账号信息';

CREATE TABLE forum_category (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '板块主键ID，系统内部唯一标识',
    parent_id BIGINT UNSIGNED DEFAULT NULL COMMENT '父级板块ID，用于支持板块分组；为空表示一级板块',
    category_name VARCHAR(50) NOT NULL COMMENT '板块名称，例如失物招领、学习交流、校园活动',
    category_code VARCHAR(50) NOT NULL COMMENT '板块编码，作为前后端交互和权限控制的业务唯一标识',
    description VARCHAR(255) DEFAULT NULL COMMENT '板块说明，描述该板块允许发布的内容范围',
    icon_url VARCHAR(255) DEFAULT NULL COMMENT '板块图标访问地址，用于前端页面展示',
    sort_order INT NOT NULL DEFAULT 0 COMMENT '排序值，数值越小展示越靠前',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '板块状态：0停用，1启用',
    create_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间，记录数据首次写入时间',
    update_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间，记录数据最近一次修改时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_forum_category_code (category_code),
    KEY idx_forum_category_parent_id (parent_id),
    KEY idx_forum_category_status_sort (status, sort_order),
    CONSTRAINT fk_forum_category_parent FOREIGN KEY (parent_id) REFERENCES forum_category (id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='论坛板块表，存储帖子分类和板块层级信息';

CREATE TABLE forum_post (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '帖子主键ID，系统内部唯一标识',
    category_id BIGINT UNSIGNED NOT NULL COMMENT '所属板块ID，关联forum_category.id',
    user_id BIGINT UNSIGNED NOT NULL COMMENT '发帖用户ID，关联campus_user.id',
    title VARCHAR(120) NOT NULL COMMENT '帖子标题，用于列表展示和搜索',
    summary VARCHAR(255) DEFAULT NULL COMMENT '帖子摘要，通常由正文截取生成，用于列表简要展示',
    content MEDIUMTEXT NOT NULL COMMENT '帖子正文内容，支持富文本或Markdown转换后的内容',
    cover_url VARCHAR(255) DEFAULT NULL COMMENT '帖子封面图片地址，可用于活动或公告类帖子展示',
    post_type TINYINT NOT NULL DEFAULT 1 COMMENT '帖子类型：1普通帖，2求助帖，3公告帖，4活动帖',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '帖子状态：0草稿，1已发布，2待审核，3审核拒绝，4已下架',
    is_top TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否置顶：0否，1是',
    is_essence TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否精华：0否，1是',
    view_count INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '浏览次数，用户打开帖子详情时累加',
    comment_count INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '评论数量，发评或删评时维护',
    like_count INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '点赞数量，点赞或取消点赞时维护',
    favorite_count INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '收藏数量，收藏或取消收藏时维护',
    publish_time DATETIME(3) DEFAULT NULL COMMENT '发布时间，草稿状态可为空',
    last_reply_time DATETIME(3) DEFAULT NULL COMMENT '最近回复时间，用于帖子列表按活跃度排序',
    create_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间，记录数据首次写入时间',
    update_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间，记录数据最近一次修改时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    KEY idx_forum_post_category_status (category_id, status),
    KEY idx_forum_post_user_id (user_id),
    KEY idx_forum_post_publish_time (publish_time),
    KEY idx_forum_post_top_essence (is_top, is_essence),
    FULLTEXT KEY ft_forum_post_title_content (title, content),
    CONSTRAINT fk_forum_post_category FOREIGN KEY (category_id) REFERENCES forum_category (id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_forum_post_user FOREIGN KEY (user_id) REFERENCES campus_user (id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='论坛帖子表，存储用户发布的主题帖内容和统计数据';

CREATE TABLE forum_comment (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '评论主键ID，系统内部唯一标识',
    post_id BIGINT UNSIGNED NOT NULL COMMENT '所属帖子ID，关联forum_post.id',
    user_id BIGINT UNSIGNED NOT NULL COMMENT '评论用户ID，关联campus_user.id',
    parent_id BIGINT UNSIGNED DEFAULT NULL COMMENT '父评论ID，用于楼中楼回复；为空表示一级评论',
    reply_to_user_id BIGINT UNSIGNED DEFAULT NULL COMMENT '被回复用户ID，用于展示回复对象和发送通知',
    content TEXT NOT NULL COMMENT '评论内容，存储用户对帖子或评论的回复文本',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '评论状态：1正常，2待审核，3审核拒绝，4已隐藏',
    like_count INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '评论点赞数量，点赞或取消点赞时维护',
    create_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间，记录数据首次写入时间',
    update_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间，记录数据最近一次修改时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    KEY idx_forum_comment_post_id (post_id),
    KEY idx_forum_comment_user_id (user_id),
    KEY idx_forum_comment_parent_id (parent_id),
    KEY idx_forum_comment_reply_to_user_id (reply_to_user_id),
    KEY idx_forum_comment_create_time (create_time),
    CONSTRAINT fk_forum_comment_post FOREIGN KEY (post_id) REFERENCES forum_post (id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_forum_comment_user FOREIGN KEY (user_id) REFERENCES campus_user (id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_forum_comment_parent FOREIGN KEY (parent_id) REFERENCES forum_comment (id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_forum_comment_reply_user FOREIGN KEY (reply_to_user_id) REFERENCES campus_user (id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='帖子评论表，存储帖子一级评论和评论回复数据';

CREATE TABLE post_like (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '帖子点赞主键ID，系统内部唯一标识',
    post_id BIGINT UNSIGNED NOT NULL COMMENT '被点赞帖子ID，关联forum_post.id',
    user_id BIGINT UNSIGNED NOT NULL COMMENT '点赞用户ID，关联campus_user.id',
    like_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '点赞时间，记录用户执行点赞操作的时间',
    create_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间，记录数据首次写入时间',
    update_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间，记录数据最近一次修改时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除；取消点赞时可置为1',
    PRIMARY KEY (id),
    UNIQUE KEY uk_post_like_post_user (post_id, user_id),
    KEY idx_post_like_user_id (user_id),
    KEY idx_post_like_like_time (like_time),
    CONSTRAINT fk_post_like_post FOREIGN KEY (post_id) REFERENCES forum_post (id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_post_like_user FOREIGN KEY (user_id) REFERENCES campus_user (id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='帖子点赞表，记录用户对帖子的点赞关系';

CREATE TABLE comment_like (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '评论点赞主键ID，系统内部唯一标识',
    comment_id BIGINT UNSIGNED NOT NULL COMMENT '被点赞评论ID，关联forum_comment.id',
    user_id BIGINT UNSIGNED NOT NULL COMMENT '点赞用户ID，关联campus_user.id',
    like_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '点赞时间，记录用户执行点赞操作的时间',
    create_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间，记录数据首次写入时间',
    update_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间，记录数据最近一次修改时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除；取消点赞时可置为1',
    PRIMARY KEY (id),
    UNIQUE KEY uk_comment_like_comment_user (comment_id, user_id),
    KEY idx_comment_like_user_id (user_id),
    KEY idx_comment_like_like_time (like_time),
    CONSTRAINT fk_comment_like_comment FOREIGN KEY (comment_id) REFERENCES forum_comment (id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_comment_like_user FOREIGN KEY (user_id) REFERENCES campus_user (id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='评论点赞表，记录用户对评论的点赞关系';

CREATE TABLE post_favorite (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '帖子收藏主键ID，系统内部唯一标识',
    post_id BIGINT UNSIGNED NOT NULL COMMENT '被收藏帖子ID，关联forum_post.id',
    user_id BIGINT UNSIGNED NOT NULL COMMENT '收藏用户ID，关联campus_user.id',
    favorite_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '收藏时间，记录用户执行收藏操作的时间',
    remark VARCHAR(100) DEFAULT NULL COMMENT '收藏备注，用户可对收藏内容进行简短标记',
    create_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间，记录数据首次写入时间',
    update_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间，记录数据最近一次修改时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除；取消收藏时可置为1',
    PRIMARY KEY (id),
    UNIQUE KEY uk_post_favorite_post_user (post_id, user_id),
    KEY idx_post_favorite_user_time (user_id, favorite_time),
    CONSTRAINT fk_post_favorite_post FOREIGN KEY (post_id) REFERENCES forum_post (id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_post_favorite_user FOREIGN KEY (user_id) REFERENCES campus_user (id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='帖子收藏表，记录用户收藏帖子的关系';

CREATE TABLE user_follow (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '用户关注主键ID，系统内部唯一标识',
    follower_id BIGINT UNSIGNED NOT NULL COMMENT '关注发起人用户ID，即谁关注别人，关联campus_user.id',
    followed_id BIGINT UNSIGNED NOT NULL COMMENT '被关注用户ID，即被谁关注，关联campus_user.id',
    follow_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '关注时间，记录关注关系建立时间',
    create_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间，记录数据首次写入时间',
    update_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间，记录数据最近一次修改时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除；取消关注时可置为1',
    PRIMARY KEY (id),
    UNIQUE KEY uk_user_follow_follower_followed (follower_id, followed_id),
    KEY idx_user_follow_followed_id (followed_id),
    KEY idx_user_follow_follow_time (follow_time),
    CONSTRAINT chk_user_follow_not_self CHECK (follower_id <> followed_id),
    CONSTRAINT fk_user_follow_follower FOREIGN KEY (follower_id) REFERENCES campus_user (id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_user_follow_followed FOREIGN KEY (followed_id) REFERENCES campus_user (id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='用户关注表，记录论坛用户之间的关注关系';

CREATE TABLE forum_report (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '举报主键ID，系统内部唯一标识',
    reporter_id BIGINT UNSIGNED NOT NULL COMMENT '举报人用户ID，关联campus_user.id',
    target_type TINYINT NOT NULL COMMENT '举报对象类型：1帖子，2评论，3用户',
    target_id BIGINT UNSIGNED NOT NULL COMMENT '举报对象ID，根据target_type对应帖子ID、评论ID或用户ID',
    reason_type TINYINT NOT NULL COMMENT '举报原因类型：1垃圾广告，2不友善言论，3违法违规，4涉黄涉暴，5其他',
    reason_detail VARCHAR(500) DEFAULT NULL COMMENT '举报补充说明，用户填写的详细举报原因',
    evidence_url VARCHAR(255) DEFAULT NULL COMMENT '举报证据图片或附件地址，可为空',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '处理状态：1待处理，2处理中，3已处理，4已驳回',
    handler_id BIGINT UNSIGNED DEFAULT NULL COMMENT '处理人用户ID，通常为管理员，关联campus_user.id',
    handle_time DATETIME(3) DEFAULT NULL COMMENT '处理时间，管理员完成举报处理时记录',
    handle_result VARCHAR(500) DEFAULT NULL COMMENT '处理结果说明，例如删除内容、禁用用户或驳回原因',
    create_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间，记录数据首次写入时间',
    update_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间，记录数据最近一次修改时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    KEY idx_forum_report_reporter_id (reporter_id),
    KEY idx_forum_report_target (target_type, target_id),
    KEY idx_forum_report_status (status),
    KEY idx_forum_report_handler_id (handler_id),
    CONSTRAINT fk_forum_report_reporter FOREIGN KEY (reporter_id) REFERENCES campus_user (id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_forum_report_handler FOREIGN KEY (handler_id) REFERENCES campus_user (id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='内容举报表，记录用户对帖子、评论或用户的举报及处理结果';

CREATE TABLE forum_notification (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '通知主键ID，系统内部唯一标识',
    receiver_id BIGINT UNSIGNED NOT NULL COMMENT '通知接收人用户ID，关联campus_user.id',
    sender_id BIGINT UNSIGNED DEFAULT NULL COMMENT '通知触发人用户ID，系统通知时可为空，关联campus_user.id',
    notification_type TINYINT NOT NULL COMMENT '通知类型：1评论回复，2帖子点赞，3评论点赞，4关注提醒，5系统公告，6举报处理',
    title VARCHAR(100) NOT NULL COMMENT '通知标题，用于消息列表展示',
    content VARCHAR(1000) NOT NULL COMMENT '通知内容，描述消息详情',
    related_type TINYINT DEFAULT NULL COMMENT '关联业务类型：1帖子，2评论，3用户，4举报；系统公告可为空',
    related_id BIGINT UNSIGNED DEFAULT NULL COMMENT '关联业务ID，根据related_type指向对应业务数据',
    is_read TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否已读：0未读，1已读',
    read_time DATETIME(3) DEFAULT NULL COMMENT '阅读时间，用户查看通知后记录',
    create_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间，记录数据首次写入时间',
    update_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间，记录数据最近一次修改时间',
    is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除标识：0未删除，1已删除',
    PRIMARY KEY (id),
    KEY idx_forum_notification_receiver_read (receiver_id, is_read),
    KEY idx_forum_notification_sender_id (sender_id),
    KEY idx_forum_notification_type (notification_type),
    KEY idx_forum_notification_related (related_type, related_id),
    KEY idx_forum_notification_create_time (create_time),
    CONSTRAINT fk_forum_notification_receiver FOREIGN KEY (receiver_id) REFERENCES campus_user (id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_forum_notification_sender FOREIGN KEY (sender_id) REFERENCES campus_user (id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='用户通知表，存储评论、点赞、关注、系统公告等站内消息';

SET FOREIGN_KEY_CHECKS = 1;
