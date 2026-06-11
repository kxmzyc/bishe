<template>
  <main class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>基于Vue3和Spring Boot的学生成绩管理系统</strong>
        <span>Vue3 Admin Scaffold</span>
      </div>
      <nav>
        <RouterLink to="/">
          <span>工作台</span>
          <small>dashboard</small>
        </RouterLink>
        <RouterLink to="/sys-role">
          <span>系统角色</span>
          <small>sys_role</small>
        </RouterLink>
        <RouterLink to="/sys-user">
          <span>系统用户</span>
          <small>sys_user</small>
        </RouterLink>
        <RouterLink to="/department">
          <span>院系</span>
          <small>department</small>
        </RouterLink>
        <RouterLink to="/major">
          <span>专业</span>
          <small>major</small>
        </RouterLink>
        <RouterLink to="/class-info">
          <span>班级</span>
          <small>class_info</small>
        </RouterLink>
        <RouterLink to="/student">
          <span>学生</span>
          <small>student</small>
        </RouterLink>
        <RouterLink to="/teacher">
          <span>教师</span>
          <small>teacher</small>
        </RouterLink>
        <RouterLink to="/course">
          <span>课程</span>
          <small>course</small>
        </RouterLink>
        <RouterLink to="/teaching-task">
          <span>教学任务</span>
          <small>teaching_task</small>
        </RouterLink>
        <RouterLink to="/student-score">
          <span>学生成绩</span>
          <small>student_score</small>
        </RouterLink>
      </nav>
    </aside>
    <section class="workspace">
      <header class="topbar">
        <div>
          <p>Bishe Factory</p>
          <h1>基于Vue3和Spring Boot的学生成绩管理系统</h1>
        </div>
        <el-tag type="success" effect="plain">CRUD Ready</el-tag>
      </header>
      <RouterView />
    </section>
  </main>
</template>
