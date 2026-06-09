<template>
  <main class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>基于Vue3和Spring Boot的图书借阅管理系统</strong>
        <span>Bishe Factory</span>
      </div>
      <nav>
        <RouterLink to="/">工作台</RouterLink>
      </nav>
    </aside>
    <section class="workspace">
      <header class="topbar">
        <h1>基于Vue3和Spring Boot的图书借阅管理系统</h1>
        <el-tag type="success" effect="plain">Vue3 Skeleton</el-tag>
      </header>
      <RouterView />
      <section class="schema-preview">
        <h2>数据模块</h2>
        <ul>
        <li>系统用户表，存储读者和管理员的基础账号信息<span>sys_user</span></li>
        <li>系统角色表，存储管理员和读者等权限角色信息<span>sys_role</span></li>
        <li>用户角色关联表，用于实现用户与角色的多对多关系<span>sys_user_role</span></li>
        <li>图书分类表，维护图书的层级分类信息<span>book_category</span></li>
        <li>出版社表，存储图书出版社的基础信息<span>publisher</span></li>
        <li>图书书目表，存储图书的标准化书目信息，一条记录表示一种图书<span>book</span></li>
        <li>图书副本表，存储每一本实体馆藏图书的状态和位置<span>book_copy</span></li>
        <li>借阅记录表，记录读者借书、续借、归还及逾期等核心业务数据<span>borrow_record</span></li>
        </ul>
      </section>
    </section>
  </main>
</template>
