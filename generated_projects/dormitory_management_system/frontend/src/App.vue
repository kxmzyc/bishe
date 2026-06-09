<template>
  <main class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>基于Vue3和Spring Boot的宿舍管理系统</strong>
        <span>Bishe Factory</span>
      </div>
      <nav>
        <RouterLink to="/">工作台</RouterLink>
      </nav>
    </aside>
    <section class="workspace">
      <header class="topbar">
        <h1>基于Vue3和Spring Boot的宿舍管理系统</h1>
        <el-tag type="success" effect="plain">Vue3 Skeleton</el-tag>
      </header>
      <RouterView />
      <section class="schema-preview">
        <h2>数据模块</h2>
        <ul>
        <li>系统用户表，存储管理员、宿管、学生等登录账号信息<span>sys_user</span></li>
        <li>系统角色表，存储系统登录用户的角色定义<span>sys_role</span></li>
        <li>用户角色关联表，用于实现一个用户拥有多个角色<span>sys_user_role</span></li>
        <li>学生信息表，存储住宿学生的基础学籍信息<span>student</span></li>
        <li>宿舍楼表，存储宿舍楼基础信息和负责宿管<span>dorm_building</span></li>
        <li>宿舍房间表，存储每栋宿舍楼下的房间信息<span>dorm_room</span></li>
        <li>宿舍床位表，存储房间内具体床位信息<span>dorm_bed</span></li>
        <li>住宿记录表，记录学生入住、退宿和调宿历史<span>accommodation_record</span></li>
        </ul>
      </section>
    </section>
  </main>
</template>
