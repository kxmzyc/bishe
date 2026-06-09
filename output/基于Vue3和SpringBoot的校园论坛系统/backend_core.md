## 1. `ForumPostServiceImpl.java`

```java
package com.campus.forum.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.campus.forum.common.exception.BizException;
import com.campus.forum.domain.dto.AuditPostDTO;
import com.campus.forum.domain.dto.EditPostDTO;
import com.campus.forum.domain.dto.PublishPostDTO;
import com.campus.forum.domain.entity.ForumNotification;
import com.campus.forum.domain.entity.ForumPost;
import com.campus.forum.domain.entity.ForumPostAudit;
import com.campus.forum.domain.entity.ForumSection;
import com.campus.forum.domain.entity.ForumUserProfile;
import com.campus.forum.domain.enums.AuditResult;
import com.campus.forum.domain.enums.NotificationType;
import com.campus.forum.domain.enums.PostStatus;
import com.campus.forum.domain.enums.SectionStatus;
import com.campus.forum.domain.enums.UserRole;
import com.campus.forum.mapper.ForumNotificationMapper;
import com.campus.forum.mapper.ForumPostAuditMapper;
import com.campus.forum.mapper.ForumPostMapper;
import com.campus.forum.mapper.ForumSectionMapper;
import com.campus.forum.mapper.ForumUserProfileMapper;
import com.campus.forum.service.ForumPostService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.Objects;

/**
 * 帖子核心业务服务：
 * 1. 发帖审核流
 * 2. 帖子编辑重新审核
 * 3. 审核状态机
 * 4. 版主 / 管理员权限边界
 * 5. 乐观锁并发控制
 */
@Service
@RequiredArgsConstructor
@Transactional(rollbackFor = Exception.class)
public class ForumPostServiceImpl extends ServiceImpl<ForumPostMapper, ForumPost> implements ForumPostService {

    private static final int TITLE_MAX_LENGTH = 80;
    private static final int CONTENT_MIN_LENGTH = 5;
    private static final int CONTENT_MAX_LENGTH = 10000;
    private static final int DAILY_POST_LIMIT = 30;

    private final ForumSectionMapper forumSectionMapper;
    private final ForumUserProfileMapper forumUserProfileMapper;
    private final ForumPostAuditMapper forumPostAuditMapper;
    private final ForumNotificationMapper forumNotificationMapper;

    /**
     * 发布帖子。
     *
     * 核心规则：
     * 1. 用户未被禁言
     * 2. 版块必须处于开放状态
     * 3. 限制普通学生每日发帖数量
     * 4. 版块开启审核时，帖子进入待审核状态
     * 5. 版块未开启审核时，帖子直接发布
     */
    @Override
    public Long publishPost(PublishPostDTO dto, Long operatorUserId) {
        validatePublishParam(dto);

        ForumUserProfile profile = getUserProfileOrThrow(operatorUserId);
        if (Boolean.TRUE.equals(profile.getMuted())) {
            throw new BizException("当前用户已被禁言，无法发布帖子");
        }

        ForumSection section = getSectionOrThrow(dto.sectionId());
        if (section.getStatus() != SectionStatus.OPEN) {
            throw new BizException("当前版块未开放，无法发布帖子");
        }

        // 普通学生每日发帖限流，避免刷屏；管理员和版主不受该限制
        if (profile.getRole() == UserRole.STUDENT) {
            long todayPostCount = baseMapper.selectCount(
                    new LambdaQueryWrapper<ForumPost>()
                            .eq(ForumPost::getAuthorId, operatorUserId)
                            .ge(ForumPost::getCreateTime, LocalDate.now().atStartOfDay())
                            .ne(ForumPost::getStatus, PostStatus.DELETED)
            );
            if (todayPostCount >= DAILY_POST_LIMIT) {
                throw new BizException("今日发帖数量已达上限，请明天再试");
            }
        }

        boolean needAudit = Boolean.TRUE.equals(section.getPostNeedAudit());

        ForumPost post = new ForumPost();
        post.setSectionId(dto.sectionId());
        post.setAuthorId(operatorUserId);
        post.setTitle(dto.title().trim());
        post.setContent(dto.content().trim());
        post.setStatus(needAudit ? PostStatus.PENDING_APPROVAL : PostStatus.PUBLISHED);
        post.setTopFlag(false);
        post.setEssenceFlag(false);
        post.setLocked(false);
        post.setViewCount(0);
        post.setLikeCount(0);
        post.setCommentCount(0);
        post.setVersion(0);
        post.setCreateTime(LocalDateTime.now());
        post.setUpdateTime(LocalDateTime.now());

        int inserted = baseMapper.insert(post);
        if (inserted != 1) {
            throw new BizException("帖子发布失败，请稍后重试");
        }

        // 进入审核流时，生成审核记录，便于答辩说明“审核过程可追踪”
        if (needAudit) {
            ForumPostAudit audit = new ForumPostAudit();
            audit.setPostId(post.getId());
            audit.setApplicantId(operatorUserId);
            audit.setAuditorId(null);
            audit.setResult(AuditResult.PENDING);
            audit.setReason("发帖进入待审核流程");
            audit.setCreateTime(LocalDateTime.now());
            forumPostAuditMapper.insert(audit);
        }

        return post.getId();
    }

    /**
     * 编辑帖子。
     *
     * 核心规则：
     * 1. 只有作者本人、版主、管理员可以编辑
     * 2. 已删除帖子不可编辑
     * 3. 普通用户编辑已发布帖子后，如果版块要求审核，则重新进入待审核
     * 4. 使用 version 乐观锁避免多人同时编辑导致覆盖
     */
    @Override
    public void editPost(EditPostDTO dto, Long operatorUserId) {
        if (dto.postId() == null) {
            throw new BizException("帖子ID不能为空");
        }
        validateEditParam(dto);

        ForumPost post = getPostOrThrow(dto.postId());
        if (post.getStatus() == PostStatus.DELETED) {
            throw new BizException("帖子已删除，无法编辑");
        }

        ForumSection section = getSectionOrThrow(post.getSectionId());
        ForumUserProfile operator = getUserProfileOrThrow(operatorUserId);

        boolean isOwner = Objects.equals(post.getAuthorId(), operatorUserId);
        boolean canModerate = canModerateSection(operator, section);

        if (!isOwner && !canModerate) {
            throw new BizException("无权限编辑该帖子");
        }

        PostStatus nextStatus = post.getStatus();

        /*
         * 普通用户修改已发布内容，需要重新审核；
         * 版主或管理员修改属于管理行为，不强制回到待审核。
         */
        boolean normalUserEditingPublishedPost =
                isOwner
                        && !canModerate
                        && post.getStatus() == PostStatus.PUBLISHED
                        && Boolean.TRUE.equals(section.getPostNeedAudit());

        if (normalUserEditingPublishedPost) {
            nextStatus = PostStatus.PENDING_APPROVAL;
        }

        int updated = baseMapper.update(null,
                new LambdaUpdateWrapper<ForumPost>()
                        .eq(ForumPost::getId, post.getId())
                        .eq(ForumPost::getVersion, post.getVersion())
                        .ne(ForumPost::getStatus, PostStatus.DELETED)
                        .set(ForumPost::getTitle, dto.title().trim())
                        .set(ForumPost::getContent, dto.content().trim())
                        .set(ForumPost::getStatus, nextStatus)
                        .set(ForumPost::getUpdateTime, LocalDateTime.now())
                        .setSql("version = version + 1")
        );

        if (updated != 1) {
            throw new BizException("帖子已被他人修改，请刷新后重试");
        }

        if (normalUserEditingPublishedPost) {
            ForumPostAudit audit = new ForumPostAudit();
            audit.setPostId(post.getId());
            audit.setApplicantId(operatorUserId);
            audit.setAuditorId(null);
            audit.setResult(AuditResult.PENDING);
            audit.setReason("帖子编辑后重新进入审核流程");
            audit.setCreateTime(LocalDateTime.now());
            forumPostAuditMapper.insert(audit);
        }
    }

    /**
     * 审核帖子。
     *
     * 状态机：
     * PENDING_APPROVAL -> PUBLISHED
     * PENDING_APPROVAL -> REJECTED
     *
     * 不允许：
     * PUBLISHED -> REJECTED
     * REJECTED -> PUBLISHED
     * DELETED -> 任意状态
     */
    @Override
    public void auditPost(AuditPostDTO dto, Long auditorUserId) {
        if (dto.postId() == null) {
            throw new BizException("帖子ID不能为空");
        }
        if (dto.result() == null) {
            throw new BizException("审核结果不能为空");
        }

        ForumPost post = getPostOrThrow(dto.postId());
        if (post.getStatus() != PostStatus.PENDING_APPROVAL) {
            throw new BizException("当前帖子不是待审核状态，无法审核");
        }

        ForumSection section = getSectionOrThrow(post.getSectionId());
        ForumUserProfile auditor = getUserProfileOrThrow(auditorUserId);

        if (!canModerateSection(auditor, section)) {
            throw new BizException("无权限审核该版块帖子");
        }

        PostStatus nextStatus;
        if (dto.result() == AuditResult.APPROVED) {
            nextStatus = PostStatus.PUBLISHED;
        } else if (dto.result() == AuditResult.REJECTED) {
            if (!StringUtils.hasText(dto.reason())) {
                throw new BizException("驳回帖子必须填写原因");
            }
            nextStatus = PostStatus.REJECTED;
        } else {
            throw new BizException("非法审核结果");
        }

        int updated = baseMapper.update(null,
                new LambdaUpdateWrapper<ForumPost>()
                        .eq(ForumPost::getId, post.getId())
                        .eq(ForumPost::getVersion, post.getVersion())
                        .eq(ForumPost::getStatus, PostStatus.PENDING_APPROVAL)
                        .set(ForumPost::getStatus, nextStatus)
                        .set(ForumPost::getUpdateTime, LocalDateTime.now())
                        .setSql("version = version + 1")
        );

        if (updated != 1) {
            throw new BizException("帖子审核状态已变化，请刷新后重试");
        }

        ForumPostAudit audit = new ForumPostAudit();
        audit.setPostId(post.getId());
        audit.setApplicantId(post.getAuthorId());
        audit.setAuditorId(auditorUserId);
        audit.setResult(dto.result());
        audit.setReason(StringUtils.hasText(dto.reason()) ? dto.reason().trim() : "审核通过");
        audit.setCreateTime(LocalDateTime.now());
        forumPostAuditMapper.insert(audit);

        ForumNotification notification = new ForumNotification();
        notification.setReceiverId(post.getAuthorId());
        notification.setSenderId(auditorUserId);
        notification.setType(NotificationType.POST_AUDIT);
        notification.setBizId(post.getId());
        notification.setContent(nextStatus == PostStatus.PUBLISHED ? "你的帖子已审核通过" : "你的帖子未通过审核：" + dto.reason());
        notification.setReadFlag(false);
        notification.setCreateTime(LocalDateTime.now());
        forumNotificationMapper.insert(notification);
    }

    /**
     * 删除帖子。
     *
     * 核心规则：
     * 1. 作者可以删除自己的帖子
     * 2. 版主可以删除自己管理版块内的帖子
     * 3. 管理员可以删除任意帖子
     * 4. 使用软删除，便于审计和恢复
     */
    @Override
    public void deletePost(Long postId, Long operatorUserId) {
        if (postId == null) {
            throw new BizException("帖子ID不能为空");
        }

        ForumPost post = getPostOrThrow(postId);
        if (post.getStatus() == PostStatus.DELETED) {
            return;
        }

        ForumSection section = getSectionOrThrow(post.getSectionId());
        ForumUserProfile operator = getUserProfileOrThrow(operatorUserId);

        boolean isOwner = Objects.equals(post.getAuthorId(), operatorUserId);
        boolean canModerate = canModerateSection(operator, section);

        if (!isOwner && !canModerate) {
            throw new BizException("无权限删除该帖子");
        }

        int updated = baseMapper.update(null,
                new LambdaUpdateWrapper<ForumPost>()
                        .eq(ForumPost::getId, post.getId())
                        .eq(ForumPost::getVersion, post.getVersion())
                        .ne(ForumPost::getStatus, PostStatus.DELETED)
                        .set(ForumPost::getStatus, PostStatus.DELETED)
                        .set(ForumPost::getUpdateTime, LocalDateTime.now())
                        .setSql("version = version + 1")
        );

        if (updated != 1) {
            throw new BizException("帖子状态已变化，请刷新后重试");
        }
    }

    private void validatePublishParam(PublishPostDTO dto) {
        if (dto == null) {
            throw new BizException("发帖参数不能为空");
        }
        if (dto.sectionId() == null) {
            throw new BizException("版块ID不能为空");
        }
        if (!StringUtils.hasText(dto.title())) {
            throw new BizException("标题不能为空");
        }
        if (dto.title().trim().length() > TITLE_MAX_LENGTH) {
            throw new BizException("标题长度不能超过" + TITLE_MAX_LENGTH + "个字符");
        }
        if (!StringUtils.hasText(dto.content())) {
            throw new BizException("正文不能为空");
        }
        int length = dto.content().trim().length();
        if (length < CONTENT_MIN_LENGTH || length > CONTENT_MAX_LENGTH) {
            throw new BizException("正文长度必须在" + CONTENT_MIN_LENGTH + "到" + CONTENT_MAX_LENGTH + "个字符之间");
        }
    }

    private void validateEditParam(EditPostDTO dto) {
        if (!StringUtils.hasText(dto.title())) {
            throw new BizException("标题不能为空");
        }
        if (dto.title().trim().length() > TITLE_MAX_LENGTH) {
            throw new BizException("标题长度不能超过" + TITLE_MAX_LENGTH + "个字符");
        }
        if (!StringUtils.hasText(dto.content())) {
            throw new BizException("正文不能为空");
        }
        int length = dto.content().trim().length();
        if (length < CONTENT_MIN_LENGTH || length > CONTENT_MAX_LENGTH) {
            throw new BizException("正文长度必须在" + CONTENT_MIN_LENGTH + "到" + CONTENT_MAX_LENGTH + "个字符之间");
        }
    }

    private ForumPost getPostOrThrow(Long postId) {
        ForumPost post = baseMapper.selectById(postId);
        if (post == null) {
            throw new BizException("帖子不存在");
        }
        return post;
    }

    private ForumSection getSectionOrThrow(Long sectionId) {
        ForumSection section = forumSectionMapper.selectById(sectionId);
        if (section == null) {
            throw new BizException("版块不存在");
        }
        return section;
    }

    private ForumUserProfile getUserProfileOrThrow(Long userId) {
        ForumUserProfile profile = forumUserProfileMapper.selectById(userId);
        if (profile == null) {
            throw new BizException("用户资料不存在");
        }
        return profile;
    }

    /**
     * 权限边界：
     * 1. ADMIN 管理所有版块
     * 2. MODERATOR 只能管理自己绑定的版块
     *
     * section.moderatorUserIds 约定存储格式：",1,2,3,"
     * 这种格式可以避免 contains("1") 误匹配 "11" 的问题。
     */
    private boolean canModerateSection(ForumUserProfile operator, ForumSection section) {
        if (operator.getRole() == UserRole.ADMIN) {
            return true;
        }
        if (operator.getRole() != UserRole.MODERATOR) {
            return false;
        }
        String moderatorUserIds = section.getModeratorUserIds();
        return StringUtils.hasText(moderatorUserIds)
                && moderatorUserIds.contains("," + operator.getUserId() + ",");
    }
}
```

---

## 2. `ForumCommentServiceImpl.java`

```java
package com.campus.forum.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.campus.forum.common.exception.BizException;
import com.campus.forum.domain.dto.AuditCommentDTO;
import com.campus.forum.domain.dto.PublishCommentDTO;
import com.campus.forum.domain.entity.ForumComment;
import com.campus.forum.domain.entity.ForumCommentLike;
import com.campus.forum.domain.entity.ForumNotification;
import com.campus.forum.domain.entity.ForumPost;
import com.campus.forum.domain.entity.ForumSection;
import com.campus.forum.domain.entity.ForumUserProfile;
import com.campus.forum.domain.enums.AuditResult;
import com.campus.forum.domain.enums.CommentStatus;
import com.campus.forum.domain.enums.NotificationType;
import com.campus.forum.domain.enums.PostStatus;
import com.campus.forum.domain.enums.UserRole;
import com.campus.forum.mapper.ForumCommentLikeMapper;
import com.campus.forum.mapper.ForumCommentMapper;
import com.campus.forum.mapper.ForumNotificationMapper;
import com.campus.forum.mapper.ForumPostMapper;
import com.campus.forum.mapper.ForumSectionMapper;
import com.campus.forum.mapper.ForumUserProfileMapper;
import com.campus.forum.service.ForumCommentService;
import lombok.RequiredArgsConstructor;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.time.LocalDateTime;
import java.util.Objects;

/**
 * 评论核心业务服务：
 * 1. 评论发布与楼层号分配
 * 2. 评论审核流
 * 3. 评论删除软删除
 * 4. 点赞并发与唯一约束处理
 * 5. 帖子锁定、删除、审核状态校验
 */
@Service
@RequiredArgsConstructor
@Transactional(rollbackFor = Exception.class)
public class ForumCommentServiceImpl extends ServiceImpl<ForumCommentMapper, ForumComment> implements ForumCommentService {

    private static final int COMMENT_MIN_LENGTH = 1;
    private static final int COMMENT_MAX_LENGTH = 2000;

    private final ForumPostMapper forumPostMapper;
    private final ForumSectionMapper forumSectionMapper;
    private final ForumUserProfileMapper forumUserProfileMapper;
    private final ForumCommentLikeMapper forumCommentLikeMapper;
    private final ForumNotificationMapper forumNotificationMapper;

    /**
     * 发布评论。
     *
     * 并发控制：
     * 1. 使用 forumPostMapper.selectByIdForUpdate(postId) 对帖子行加排他锁
     * 2. 在同一个事务中分配 floorNo
     * 3. 保证高并发评论时楼层号不重复、不跳乱
     *
     * 说明：
     * selectByIdForUpdate 是 Mapper 中的自定义方法，SQL 语义为：
     * select * from forum_post where id = #{postId} for update
     */
    @Override
    public Long publishComment(PublishCommentDTO dto, Long operatorUserId) {
        validatePublishCommentParam(dto);

        ForumUserProfile profile = getUserProfileOrThrow(operatorUserId);
        if (Boolean.TRUE.equals(profile.getMuted())) {
            throw new BizException("当前用户已被禁言，无法发表评论");
        }

        /*
         * 对帖子加行锁：
         * - 防止多个用户同时评论时 commentSeq 分配冲突
         * - 防止评论过程中帖子被删除或锁定
         */
        ForumPost post = forumPostMapper.selectByIdForUpdate(dto.postId());
        if (post == null) {
            throw new BizException("帖子不存在");
        }
        if (post.getStatus() != PostStatus.PUBLISHED) {
            throw new BizException("帖子未发布，无法评论");
        }
        if (Boolean.TRUE.equals(post.getLocked())) {
            throw new BizException("帖子已被锁定，无法评论");
        }

        ForumSection section = getSectionOrThrow(post.getSectionId());

        ForumComment parentComment = null;
        if (dto.parentId() != null) {
            parentComment = getCommentOrThrow(dto.parentId());
            if (!Objects.equals(parentComment.getPostId(), post.getId())) {
                throw new BizException("父评论不属于当前帖子");
            }
            if (parentComment.getStatus() != CommentStatus.PUBLISHED) {
                throw new BizException("父评论不可回复");
            }
        }

        boolean needAudit = Boolean.TRUE.equals(section.getCommentNeedAudit());
        CommentStatus nextStatus = needAudit ? CommentStatus.PENDING_APPROVAL : CommentStatus.PUBLISHED;

        int nextFloorNo = post.getCommentSeq() + 1;

        ForumComment comment = new ForumComment();
        comment.setPostId(post.getId());
        comment.setSectionId(post.getSectionId());
        comment.setAuthorId(operatorUserId);
        comment.setParentId(dto.parentId());
        comment.setRootId(resolveRootId(parentComment));
        comment.setReplyToUserId(parentComment == null ? post.getAuthorId() : parentComment.getAuthorId());
        comment.setFloorNo(nextFloorNo);
        comment.setContent(dto.content().trim());
        comment.setStatus(nextStatus);
        comment.setLikeCount(0);
        comment.setVersion(0);
        comment.setCreateTime(LocalDateTime.now());
        comment.setUpdateTime(LocalDateTime.now());

        int inserted = baseMapper.insert(comment);
        if (inserted != 1) {
            throw new BizException("评论发布失败，请稍后重试");
        }

        /*
         * commentSeq：用于楼层分配，审核不通过也不回退，避免并发下楼层复用。
         * commentCount：只统计可见评论，待审核评论暂不增加。
         */
        post.setCommentSeq(nextFloorNo);
        if (nextStatus == CommentStatus.PUBLISHED) {
            post.setCommentCount(post.getCommentCount() + 1);
        }
        post.setUpdateTime(LocalDateTime.now());

        int postUpdated = forumPostMapper.updateById(post);
        if (postUpdated != 1) {
            throw new BizException("帖子评论计数更新失败");
        }

        if (nextStatus == CommentStatus.PUBLISHED) {
            createCommentNotificationIfNecessary(comment, operatorUserId);
        }

        return comment.getId();
    }

    /**
     * 审核评论。
     *
     * 状态机：
     * PENDING_APPROVAL -> PUBLISHED
     * PENDING_APPROVAL -> REJECTED
     *
     * 审核通过后才增加帖子可见评论数。
     */
    @Override
    public void auditComment(AuditCommentDTO dto, Long auditorUserId) {
        if (dto.commentId() == null) {
            throw new BizException("评论ID不能为空");
        }
        if (dto.result() == null) {
            throw new BizException("审核结果不能为空");
        }

        ForumComment comment = getCommentOrThrow(dto.commentId());
        if (comment.getStatus() != CommentStatus.PENDING_APPROVAL) {
            throw new BizException("当前评论不是待审核状态");
        }

        ForumPost post = forumPostMapper.selectById(comment.getPostId());
        if (post == null || post.getStatus() == PostStatus.DELETED) {
            throw new BizException("帖子不存在或已删除");
        }

        ForumSection section = getSectionOrThrow(comment.getSectionId());
        ForumUserProfile auditor = getUserProfileOrThrow(auditorUserId);

        if (!canModerateSection(auditor, section)) {
            throw new BizException("无权限审核该版块评论");
        }

        CommentStatus nextStatus;
        if (dto.result() == AuditResult.APPROVED) {
            nextStatus = CommentStatus.PUBLISHED;
        } else if (dto.result() == AuditResult.REJECTED) {
            if (!StringUtils.hasText(dto.reason())) {
                throw new BizException("驳回评论必须填写原因");
            }
            nextStatus = CommentStatus.REJECTED;
        } else {
            throw new BizException("非法审核结果");
        }

        int updated = baseMapper.update(null,
                new LambdaUpdateWrapper<ForumComment>()
                        .eq(ForumComment::getId, comment.getId())
                        .eq(ForumComment::getVersion, comment.getVersion())
                        .eq(ForumComment::getStatus, CommentStatus.PENDING_APPROVAL)
                        .set(ForumComment::getStatus, nextStatus)
                        .set(ForumComment::getAuditUserId, auditorUserId)
                        .set(ForumComment::getAuditReason, StringUtils.hasText(dto.reason()) ? dto.reason().trim() : "审核通过")
                        .set(ForumComment::getAuditTime, LocalDateTime.now())
                        .set(ForumComment::getUpdateTime, LocalDateTime.now())
                        .setSql("version = version + 1")
        );

        if (updated != 1) {
            throw new BizException("评论状态已变化，请刷新后重试");
        }

        if (nextStatus == CommentStatus.PUBLISHED) {
            int countUpdated = forumPostMapper.update(null,
                    new LambdaUpdateWrapper<ForumPost>()
                            .eq(ForumPost::getId, comment.getPostId())
                            .ne(ForumPost::getStatus, PostStatus.DELETED)
                            .set(ForumPost::getUpdateTime, LocalDateTime.now())
                            .setSql("comment_count = comment_count + 1")
            );

            if (countUpdated != 1) {
                throw new BizException("帖子评论数更新失败");
            }

            createCommentNotificationIfNecessary(comment, comment.getAuthorId());
        }
    }

    /**
     * 删除评论。
     *
     * 设计取舍：
     * 1. 不物理删除，避免破坏楼层和回复链
     * 2. 内容替换为占位文案，保留审计信息
     * 3. 只有作者、版主、管理员可删除
     * 4. 已发布评论删除后，需要扣减帖子可见评论数
     */
    @Override
    public void deleteComment(Long commentId, Long operatorUserId) {
        if (commentId == null) {
            throw new BizException("评论ID不能为空");
        }

        ForumComment comment = getCommentOrThrow(commentId);
        if (comment.getStatus() == CommentStatus.DELETED) {
            return;
        }

        ForumSection section = getSectionOrThrow(comment.getSectionId());
        ForumUserProfile operator = getUserProfileOrThrow(operatorUserId);

        boolean isOwner = Objects.equals(comment.getAuthorId(), operatorUserId);
        boolean canModerate = canModerateSection(operator, section);

        if (!isOwner && !canModerate) {
            throw new BizException("无权限删除该评论");
        }

        CommentStatus oldStatus = comment.getStatus();

        int updated = baseMapper.update(null,
                new LambdaUpdateWrapper<ForumComment>()
                        .eq(ForumComment::getId, comment.getId())
                        .eq(ForumComment::getVersion, comment.getVersion())
                        .ne(ForumComment::getStatus, CommentStatus.DELETED)
                        .set(ForumComment::getStatus, CommentStatus.DELETED)
                        .set(ForumComment::getContent, "该评论已被删除")
                        .set(ForumComment::getDeleteUserId, operatorUserId)
                        .set(ForumComment::getDeleteTime, LocalDateTime.now())
                        .set(ForumComment::getUpdateTime, LocalDateTime.now())
                        .setSql("version = version + 1")
        );

        if (updated != 1) {
            throw new BizException("评论状态已变化，请刷新后重试");
        }

        if (oldStatus == CommentStatus.PUBLISHED) {
            int countUpdated = forumPostMapper.update(null,
                    new LambdaUpdateWrapper<ForumPost>()
                            .eq(ForumPost::getId, comment.getPostId())
                            .gt(ForumPost::getCommentCount, 0)
                            .set(ForumPost::getUpdateTime, LocalDateTime.now())
                            .setSql("comment_count = comment_count - 1")
            );

            if (countUpdated != 1) {
                throw new BizException("帖子评论数扣减失败");
            }
        }
    }

    /**
     * 评论点赞 / 取消点赞。
     *
     * 并发控制：
     * 1. forum_comment_like 表必须建立唯一索引 uk_comment_user(comment_id, user_id)
     * 2. 插入点赞记录时，如果并发重复插入，会抛 DuplicateKeyException
     * 3. 点赞数使用 SQL 原子自增 / 自减，避免先查后改导致丢失更新
     *
     * 返回值：
     * true  表示当前结果为已点赞
     * false 表示当前结果为未点赞
     */
    @Override
    public boolean toggleLikeComment(Long commentId, Long operatorUserId) {
        if (commentId == null) {
            throw new BizException("评论ID不能为空");
        }

        ForumComment comment = getCommentOrThrow(commentId);
        if (comment.getStatus() != CommentStatus.PUBLISHED) {
            throw new BizException("只能点赞已发布评论");
        }

        ForumCommentLike existed = forumCommentLikeMapper.selectOne(
                new LambdaQueryWrapper<ForumCommentLike>()
                        .eq(ForumCommentLike::getCommentId, commentId)
                        .eq(ForumCommentLike::getUserId, operatorUserId)
                        .last("limit 1")
        );

        if (existed != null) {
            int deleted = forumCommentLikeMapper.deleteById(existed.getId());
            if (deleted != 1) {
                throw new BizException("取消点赞失败，请稍后重试");
            }

            int countUpdated = baseMapper.update(null,
                    new LambdaUpdateWrapper<ForumComment>()
                            .eq(ForumComment::getId, commentId)
                            .gt(ForumComment::getLikeCount, 0)
                            .set(ForumComment::getUpdateTime, LocalDateTime.now())
                            .setSql("like_count = like_count - 1")
            );

            if (countUpdated != 1) {
                throw new BizException("评论点赞数扣减失败");
            }

            return false;
        }

        ForumCommentLike like = new ForumCommentLike();
        like.setCommentId(commentId);
        like.setUserId(operatorUserId);
        like.setCreateTime(LocalDateTime.now());

        try {
            int inserted = forumCommentLikeMapper.insert(like);
            if (inserted != 1) {
                throw new BizException("点赞失败，请稍后重试");
            }
        } catch (DuplicateKeyException duplicateKeyException) {
            // 并发场景下，另一个请求已经完成点赞，本次直接认为最终状态为已点赞
            return true;
        }

        int countUpdated = baseMapper.update(null,
                new LambdaUpdateWrapper<ForumComment>()
                        .eq(ForumComment::getId, commentId)
                        .eq(ForumComment::getStatus, CommentStatus.PUBLISHED)
                        .set(ForumComment::getUpdateTime, LocalDateTime.now())
                        .setSql("like_count = like_count + 1")
        );

        if (countUpdated != 1) {
            throw new BizException("评论点赞数更新失败");
        }

        return true;
    }

    private void validatePublishCommentParam(PublishCommentDTO dto) {
        if (dto == null) {
            throw new BizException("评论参数不能为空");
        }
        if (dto.postId() == null) {
            throw new BizException("帖子ID不能为空");
        }
        if (!StringUtils.hasText(dto.content())) {
            throw new BizException("评论内容不能为空");
        }
        int length = dto.content().trim().length();
        if (length < COMMENT_MIN_LENGTH || length > COMMENT_MAX_LENGTH) {
            throw new BizException("评论长度必须在" + COMMENT_MIN_LENGTH + "到" + COMMENT_MAX_LENGTH + "个字符之间");
        }
    }

    private Long resolveRootId(ForumComment parentComment) {
        if (parentComment == null) {
            return null;
        }
        return parentComment.getRootId() == null ? parentComment.getId() : parentComment.getRootId();
    }

    private ForumComment getCommentOrThrow(Long commentId) {
        ForumComment comment = baseMapper.selectById(commentId);
        if (comment == null) {
            throw new BizException("评论不存在");
        }
        return comment;
    }

    private ForumSection getSectionOrThrow(Long sectionId) {
        ForumSection section = forumSectionMapper.selectById(sectionId);
        if (section == null) {
            throw new BizException("版块不存在");
        }
        return section;
    }

    private ForumUserProfile getUserProfileOrThrow(Long userId) {
        ForumUserProfile profile = forumUserProfileMapper.selectById(userId);
        if (profile == null) {
            throw new BizException("用户资料不存在");
        }
        return profile;
    }

    private void createCommentNotificationIfNecessary(ForumComment comment, Long senderUserId) {
        Long receiverId = comment.getReplyToUserId();

        if (receiverId == null || Objects.equals(receiverId, senderUserId)) {
            return;
        }

        ForumNotification notification = new ForumNotification();
        notification.setReceiverId(receiverId);
        notification.setSenderId(senderUserId);
        notification.setType(NotificationType.COMMENT_REPLY);
        notification.setBizId(comment.getId());
        notification.setContent("你收到了一条新的评论回复");
        notification.setReadFlag(false);
        notification.setCreateTime(LocalDateTime.now());

        forumNotificationMapper.insert(notification);
    }

    /**
     * 权限边界：
     * 1. ADMIN 管理所有版块
     * 2. MODERATOR 只能管理自己绑定的版块
     *
     * section.moderatorUserIds 约定存储格式：",1,2,3,"
     */
    private boolean canModerateSection(ForumUserProfile operator, ForumSection section) {
        if (operator.getRole() == UserRole.ADMIN) {
            return true;
        }
        if (operator.getRole() != UserRole.MODERATOR) {
            return false;
        }
        String moderatorUserIds = section.getModeratorUserIds();
        return StringUtils.hasText(moderatorUserIds)
                && moderatorUserIds.contains("," + operator.getUserId() + ",");
    }
}
```
