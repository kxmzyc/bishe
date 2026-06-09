<template>
  <main class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>基于Vue3和Spring Boot的学生成绩管理系统</strong>
        <span>Bishe Factory</span>
      </div>
      <nav>
        <RouterLink to="/">工作台</RouterLink>
      </nav>
    </aside>
    <section class="workspace">
      <header class="topbar">
        <h1>基于Vue3和Spring Boot的学生成绩管理系统</h1>
        <el-tag type="success" effect="plain">Vue3 Skeleton</el-tag>
      </header>
      <RouterView />
      <section class="schema-preview">
        <h2>数据模块</h2>
        <ul>
        <li>系统角色表，维护学生成绩管理系统中的用户角色信息<span>sys_role</span></li>
        <li>系统用户表，保存管理员、教师、学生的统一登录账号信息<span>sys_user</span></li>
        <li>院系表，维护学校院系基础信息<span>department</span></li>
        <li>专业表，维护院系下属专业信息<span>major</span></li>
        <li>班级表，维护专业下的行政班级信息<span>class_info</span></li>
        <li>学生表，维护学生学籍和班级归属信息<span>student</span></li>
        <li>教师表，维护教师档案和院系归属信息<span>teacher</span></li>
        <li>课程表，维护课程基础信息和学分学时信息<span>course</span></li>
        </ul>
      </section>
    </section>
  </main>
</template>
