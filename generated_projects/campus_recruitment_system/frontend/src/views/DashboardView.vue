<template>
  <section class="dashboard">
    <div class="hero-panel">
      <div>
        <p>Generated Admin</p>
        <h2>基于Vue3和Spring Boot的校园招聘管理系统</h2>
      </div>
      <el-tag size="large" type="success" effect="dark">Spring Boot API /api</el-tag>
    </div>
    <el-row :gutter="16" class="metric-row">
      <el-col :xs="24" :sm="8">
        <el-statistic title="数据模块" :value="13" />
      </el-col>
      <el-col :xs="24" :sm="8">
        <el-statistic title="字段总数" :value="182" />
      </el-col>
      <el-col :xs="24" :sm="8">
        <el-statistic title="CRUD 页面" :value="13" />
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
        <strong>学生档案</strong>
        <span>student_profile</span>
        <RouterLink to="/student-profile">进入管理</RouterLink>
      </article>
      <article>
        <strong>企业档案</strong>
        <span>enterprise_profile</span>
        <RouterLink to="/enterprise-profile">进入管理</RouterLink>
      </article>
      <article>
        <strong>企业招聘人员</strong>
        <span>recruiter_profile</span>
        <RouterLink to="/recruiter-profile">进入管理</RouterLink>
      </article>
      <article>
        <strong>招聘岗位</strong>
        <span>job_position</span>
        <RouterLink to="/job-position">进入管理</RouterLink>
      </article>
      <article>
        <strong>学生简历</strong>
        <span>resume</span>
        <RouterLink to="/resume">进入管理</RouterLink>
      </article>
      <article>
        <strong>岗位投递</strong>
        <span>job_application</span>
        <RouterLink to="/job-application">进入管理</RouterLink>
      </article>
      <article>
        <strong>面试安排</strong>
        <span>interview_schedule</span>
        <RouterLink to="/interview-schedule">进入管理</RouterLink>
      </article>
      <article>
        <strong>录用通知</strong>
        <span>offer_record</span>
        <RouterLink to="/offer-record">进入管理</RouterLink>
      </article>
      <article>
        <strong>招聘会</strong>
        <span>job_fair</span>
        <RouterLink to="/job-fair">进入管理</RouterLink>
      </article>
      <article>
        <strong>招聘会企业报名</strong>
        <span>job_fair_registration</span>
        <RouterLink to="/job-fair-registration">进入管理</RouterLink>
      </article>
      <article>
        <strong>消息通知</strong>
        <span>notification_message</span>
        <RouterLink to="/notification-message">进入管理</RouterLink>
      </article>
    </section>
  </section>
</template>
