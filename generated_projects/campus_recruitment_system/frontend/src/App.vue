<template>
  <main class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>基于Vue3和Spring Boot的校园招聘管理系统</strong>
        <span>Bishe Factory</span>
      </div>
      <nav>
        <RouterLink to="/">工作台</RouterLink>
      </nav>
    </aside>
    <section class="workspace">
      <header class="topbar">
        <h1>基于Vue3和Spring Boot的校园招聘管理系统</h1>
        <el-tag type="success" effect="plain">Vue3 Skeleton</el-tag>
      </header>
      <RouterView />
      <section class="schema-preview">
        <h2>数据模块</h2>
        <ul>
        <li>系统角色表，维护用户权限角色基础数据<span>sys_role</span></li>
        <li>系统用户表，保存学生、企业、教师和管理员的统一登录信息<span>sys_user</span></li>
        <li>学生档案表，保存学生学籍、专业、毕业年份和就业状态信息<span>student_profile</span></li>
        <li>企业档案表，保存入驻校园招聘系统的企业主体信息和审核状态<span>enterprise_profile</span></li>
        <li>企业招聘人员表，保存企业HR联系人及其所属企业关系<span>recruiter_profile</span></li>
        <li>招聘岗位表，保存企业发布的校园招聘职位信息<span>job_position</span></li>
        <li>学生简历表，保存学生在线简历、附件简历和求职意向信息<span>resume</span></li>
        <li>岗位投递表，记录学生对招聘岗位的简历投递及处理进度<span>job_application</span></li>
        </ul>
      </section>
    </section>
  </main>
</template>
