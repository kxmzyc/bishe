<template>
  <main class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>基于Vue3和Spring Boot的校园论坛系统</strong>
        <span>Bishe Factory</span>
      </div>
      <nav>
        <RouterLink to="/">工作台</RouterLink>
      </nav>
    </aside>
    <section class="workspace">
      <header class="topbar">
        <h1>基于Vue3和Spring Boot的校园论坛系统</h1>
        <el-tag type="success" effect="plain">Vue3 Skeleton</el-tag>
      </header>
      <RouterView />
      <section class="schema-preview">
        <h2>数据模块</h2>
        <ul>
        <li>校园论坛用户表，存储学生、教师和管理员账号信息<span>campus_user</span></li>
        <li>论坛板块表，存储帖子分类和板块层级信息<span>forum_category</span></li>
        <li>论坛帖子表，存储用户发布的主题帖内容和统计数据<span>forum_post</span></li>
        <li>帖子评论表，存储帖子一级评论和评论回复数据<span>forum_comment</span></li>
        <li>帖子点赞表，记录用户对帖子的点赞关系<span>post_like</span></li>
        <li>评论点赞表，记录用户对评论的点赞关系<span>comment_like</span></li>
        <li>帖子收藏表，记录用户收藏帖子的关系<span>post_favorite</span></li>
        <li>用户关注表，记录论坛用户之间的关注关系<span>user_follow</span></li>
        </ul>
      </section>
    </section>
  </main>
</template>
