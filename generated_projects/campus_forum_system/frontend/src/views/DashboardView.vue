<template>
  <section class="dashboard">
    <div class="hero-panel">
      <div>
        <p>Generated Admin</p>
        <h2>基于Vue3和Spring Boot的校园论坛系统</h2>
      </div>
      <el-tag size="large" type="success" effect="dark">Spring Boot API /api</el-tag>
    </div>
    <el-row :gutter="16" class="metric-row">
      <el-col :xs="24" :sm="8">
        <el-statistic title="数据模块" :value="10" />
      </el-col>
      <el-col :xs="24" :sm="8">
        <el-statistic title="字段总数" :value="116" />
      </el-col>
      <el-col :xs="24" :sm="8">
        <el-statistic title="CRUD 页面" :value="10" />
      </el-col>
    </el-row>
    <section class="module-grid">
      <article>
        <strong>校园论坛用户</strong>
        <span>campus_user</span>
        <RouterLink to="/campus-user">进入管理</RouterLink>
      </article>
      <article>
        <strong>论坛板块</strong>
        <span>forum_category</span>
        <RouterLink to="/forum-category">进入管理</RouterLink>
      </article>
      <article>
        <strong>论坛帖子</strong>
        <span>forum_post</span>
        <RouterLink to="/forum-post">进入管理</RouterLink>
      </article>
      <article>
        <strong>帖子评论</strong>
        <span>forum_comment</span>
        <RouterLink to="/forum-comment">进入管理</RouterLink>
      </article>
      <article>
        <strong>帖子点赞</strong>
        <span>post_like</span>
        <RouterLink to="/post-like">进入管理</RouterLink>
      </article>
      <article>
        <strong>评论点赞</strong>
        <span>comment_like</span>
        <RouterLink to="/comment-like">进入管理</RouterLink>
      </article>
      <article>
        <strong>帖子收藏</strong>
        <span>post_favorite</span>
        <RouterLink to="/post-favorite">进入管理</RouterLink>
      </article>
      <article>
        <strong>用户关注</strong>
        <span>user_follow</span>
        <RouterLink to="/user-follow">进入管理</RouterLink>
      </article>
      <article>
        <strong>内容举报</strong>
        <span>forum_report</span>
        <RouterLink to="/forum-report">进入管理</RouterLink>
      </article>
      <article>
        <strong>用户通知</strong>
        <span>forum_notification</span>
        <RouterLink to="/forum-notification">进入管理</RouterLink>
      </article>
    </section>
  </section>
</template>
