<template>
  <section class="dashboard">
    <div class="hero-panel">
      <div>
        <p>Generated Admin</p>
        <h2>基于Vue3和Spring Boot的图书借阅管理系统</h2>
      </div>
      <el-tag size="large" type="success" effect="dark">Spring Boot API /api</el-tag>
    </div>
    <el-row :gutter="16" class="metric-row">
      <el-col :xs="24" :sm="8">
        <el-statistic title="数据模块" :value="11" />
      </el-col>
      <el-col :xs="24" :sm="8">
        <el-statistic title="字段总数" :value="121" />
      </el-col>
      <el-col :xs="24" :sm="8">
        <el-statistic title="CRUD 页面" :value="11" />
      </el-col>
    </el-row>
    <section class="module-grid">
      <article>
        <strong>系统用户</strong>
        <span>sys_user</span>
        <RouterLink to="/sys-user">进入管理</RouterLink>
      </article>
      <article>
        <strong>系统角色</strong>
        <span>sys_role</span>
        <RouterLink to="/sys-role">进入管理</RouterLink>
      </article>
      <article>
        <strong>用户角色关联</strong>
        <span>sys_user_role</span>
        <RouterLink to="/sys-user-role">进入管理</RouterLink>
      </article>
      <article>
        <strong>图书分类</strong>
        <span>book_category</span>
        <RouterLink to="/book-category">进入管理</RouterLink>
      </article>
      <article>
        <strong>出版社</strong>
        <span>publisher</span>
        <RouterLink to="/publisher">进入管理</RouterLink>
      </article>
      <article>
        <strong>图书书目</strong>
        <span>book</span>
        <RouterLink to="/book">进入管理</RouterLink>
      </article>
      <article>
        <strong>图书副本</strong>
        <span>book_copy</span>
        <RouterLink to="/book-copy">进入管理</RouterLink>
      </article>
      <article>
        <strong>借阅记录</strong>
        <span>borrow_record</span>
        <RouterLink to="/borrow-record">进入管理</RouterLink>
      </article>
      <article>
        <strong>图书预约</strong>
        <span>reservation</span>
        <RouterLink to="/reservation">进入管理</RouterLink>
      </article>
      <article>
        <strong>罚款记录</strong>
        <span>fine_record</span>
        <RouterLink to="/fine-record">进入管理</RouterLink>
      </article>
      <article>
        <strong>系统公告</strong>
        <span>announcement</span>
        <RouterLink to="/announcement">进入管理</RouterLink>
      </article>
    </section>
  </section>
</template>
