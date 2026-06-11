<template>
  <main class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>基于Vue3和Spring Boot的校园招聘管理系统</strong>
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
        <RouterLink to="/student-profile">
          <span>学生档案</span>
          <small>student_profile</small>
        </RouterLink>
        <RouterLink to="/enterprise-profile">
          <span>企业档案</span>
          <small>enterprise_profile</small>
        </RouterLink>
        <RouterLink to="/recruiter-profile">
          <span>企业招聘人员</span>
          <small>recruiter_profile</small>
        </RouterLink>
        <RouterLink to="/job-position">
          <span>招聘岗位</span>
          <small>job_position</small>
        </RouterLink>
        <RouterLink to="/resume">
          <span>学生简历</span>
          <small>resume</small>
        </RouterLink>
        <RouterLink to="/job-application">
          <span>岗位投递</span>
          <small>job_application</small>
        </RouterLink>
        <RouterLink to="/interview-schedule">
          <span>面试安排</span>
          <small>interview_schedule</small>
        </RouterLink>
        <RouterLink to="/offer-record">
          <span>录用通知</span>
          <small>offer_record</small>
        </RouterLink>
        <RouterLink to="/job-fair">
          <span>招聘会</span>
          <small>job_fair</small>
        </RouterLink>
        <RouterLink to="/job-fair-registration">
          <span>招聘会企业报名</span>
          <small>job_fair_registration</small>
        </RouterLink>
        <RouterLink to="/notification-message">
          <span>消息通知</span>
          <small>notification_message</small>
        </RouterLink>
      </nav>
    </aside>
    <section class="workspace">
      <header class="topbar">
        <div>
          <p>Bishe Factory</p>
          <h1>基于Vue3和Spring Boot的校园招聘管理系统</h1>
        </div>
        <el-tag type="success" effect="plain">CRUD Ready</el-tag>
      </header>
      <RouterView />
    </section>
  </main>
</template>
