<template>
  <section class="dashboard">
    <div class="hero-panel">
      <div>
        <p>Generated Admin</p>
        <h2>基于Vue3和Spring Boot的学生成绩管理系统</h2>
      </div>
      <el-tag size="large" type="success" effect="dark">Spring Boot API /api</el-tag>
    </div>
    <el-row :gutter="16" class="metric-row">
      <el-col :xs="24" :sm="8">
        <el-statistic title="数据模块" :value="10" />
      </el-col>
      <el-col :xs="24" :sm="8">
        <el-statistic title="字段总数" :value="121" />
      </el-col>
      <el-col :xs="24" :sm="8">
        <el-statistic title="CRUD 页面" :value="10" />
      </el-col>
    </el-row>
    <section class="module-grid">
      <article>
        <strong>系统角色</strong>
        <span>sys_role</span>
        <RouterLink to="/sys-role">进入管理</RouterLink>
      </article>
      <article>
        <strong>系统用户</strong>
        <span>sys_user</span>
        <RouterLink to="/sys-user">进入管理</RouterLink>
      </article>
      <article>
        <strong>院系</strong>
        <span>department</span>
        <RouterLink to="/department">进入管理</RouterLink>
      </article>
      <article>
        <strong>专业</strong>
        <span>major</span>
        <RouterLink to="/major">进入管理</RouterLink>
      </article>
      <article>
        <strong>班级</strong>
        <span>class_info</span>
        <RouterLink to="/class-info">进入管理</RouterLink>
      </article>
      <article>
        <strong>学生</strong>
        <span>student</span>
        <RouterLink to="/student">进入管理</RouterLink>
      </article>
      <article>
        <strong>教师</strong>
        <span>teacher</span>
        <RouterLink to="/teacher">进入管理</RouterLink>
      </article>
      <article>
        <strong>课程</strong>
        <span>course</span>
        <RouterLink to="/course">进入管理</RouterLink>
      </article>
      <article>
        <strong>教学任务</strong>
        <span>teaching_task</span>
        <RouterLink to="/teaching-task">进入管理</RouterLink>
      </article>
      <article>
        <strong>学生成绩</strong>
        <span>student_score</span>
        <RouterLink to="/student-score">进入管理</RouterLink>
      </article>
    </section>
  </section>
</template>
