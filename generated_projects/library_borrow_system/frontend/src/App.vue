<template>
  <main class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>基于Vue3和Spring Boot的图书借阅管理系统</strong>
        <span>Vue3 Admin Scaffold</span>
      </div>
      <nav>
        <RouterLink to="/">
          <span>工作台</span>
          <small>dashboard</small>
        </RouterLink>
        <RouterLink to="/sys-user">
          <span>系统用户</span>
          <small>sys_user</small>
        </RouterLink>
        <RouterLink to="/sys-role">
          <span>系统角色</span>
          <small>sys_role</small>
        </RouterLink>
        <RouterLink to="/sys-user-role">
          <span>用户角色关联</span>
          <small>sys_user_role</small>
        </RouterLink>
        <RouterLink to="/book-category">
          <span>图书分类</span>
          <small>book_category</small>
        </RouterLink>
        <RouterLink to="/publisher">
          <span>出版社</span>
          <small>publisher</small>
        </RouterLink>
        <RouterLink to="/book">
          <span>图书书目</span>
          <small>book</small>
        </RouterLink>
        <RouterLink to="/book-copy">
          <span>图书副本</span>
          <small>book_copy</small>
        </RouterLink>
        <RouterLink to="/borrow-record">
          <span>借阅记录</span>
          <small>borrow_record</small>
        </RouterLink>
        <RouterLink to="/reservation">
          <span>图书预约</span>
          <small>reservation</small>
        </RouterLink>
        <RouterLink to="/fine-record">
          <span>罚款记录</span>
          <small>fine_record</small>
        </RouterLink>
        <RouterLink to="/announcement">
          <span>系统公告</span>
          <small>announcement</small>
        </RouterLink>
      </nav>
    </aside>
    <section class="workspace">
      <header class="topbar">
        <div>
          <p>Bishe Factory</p>
          <h1>基于Vue3和Spring Boot的图书借阅管理系统</h1>
        </div>
        <el-tag type="success" effect="plain">CRUD Ready</el-tag>
      </header>
      <RouterView />
    </section>
  </main>
</template>
