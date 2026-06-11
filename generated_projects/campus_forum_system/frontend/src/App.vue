<template>
  <main class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>基于Vue3和Spring Boot的校园论坛系统</strong>
        <span>Vue3 Admin Scaffold</span>
      </div>
      <nav>
        <RouterLink to="/">
          <span>工作台</span>
          <small>dashboard</small>
        </RouterLink>
        <RouterLink to="/campus-user">
          <span>校园论坛用户</span>
          <small>campus_user</small>
        </RouterLink>
        <RouterLink to="/forum-category">
          <span>论坛板块</span>
          <small>forum_category</small>
        </RouterLink>
        <RouterLink to="/forum-post">
          <span>论坛帖子</span>
          <small>forum_post</small>
        </RouterLink>
        <RouterLink to="/forum-comment">
          <span>帖子评论</span>
          <small>forum_comment</small>
        </RouterLink>
        <RouterLink to="/post-like">
          <span>帖子点赞</span>
          <small>post_like</small>
        </RouterLink>
        <RouterLink to="/comment-like">
          <span>评论点赞</span>
          <small>comment_like</small>
        </RouterLink>
        <RouterLink to="/post-favorite">
          <span>帖子收藏</span>
          <small>post_favorite</small>
        </RouterLink>
        <RouterLink to="/user-follow">
          <span>用户关注</span>
          <small>user_follow</small>
        </RouterLink>
        <RouterLink to="/forum-report">
          <span>内容举报</span>
          <small>forum_report</small>
        </RouterLink>
        <RouterLink to="/forum-notification">
          <span>用户通知</span>
          <small>forum_notification</small>
        </RouterLink>
      </nav>
    </aside>
    <section class="workspace">
      <header class="topbar">
        <div>
          <p>Bishe Factory</p>
          <h1>基于Vue3和Spring Boot的校园论坛系统</h1>
        </div>
        <el-tag type="success" effect="plain">CRUD Ready</el-tag>
      </header>
      <RouterView />
    </section>
  </main>
</template>
