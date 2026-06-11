<template>
  <main class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>基于Vue3和Spring Boot的宿舍管理系统</strong>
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
        <RouterLink to="/student">
          <span>学生信息</span>
          <small>student</small>
        </RouterLink>
        <RouterLink to="/dorm-building">
          <span>宿舍楼</span>
          <small>dorm_building</small>
        </RouterLink>
        <RouterLink to="/dorm-room">
          <span>宿舍房间</span>
          <small>dorm_room</small>
        </RouterLink>
        <RouterLink to="/dorm-bed">
          <span>宿舍床位</span>
          <small>dorm_bed</small>
        </RouterLink>
        <RouterLink to="/accommodation-record">
          <span>住宿记录</span>
          <small>accommodation_record</small>
        </RouterLink>
        <RouterLink to="/repair-order">
          <span>报修工单</span>
          <small>repair_order</small>
        </RouterLink>
        <RouterLink to="/visitor-record">
          <span>访客登记</span>
          <small>visitor_record</small>
        </RouterLink>
        <RouterLink to="/fee-bill">
          <span>费用账单</span>
          <small>fee_bill</small>
        </RouterLink>
        <RouterLink to="/notice">
          <span>公告通知</span>
          <small>notice</small>
        </RouterLink>
      </nav>
    </aside>
    <section class="workspace">
      <header class="topbar">
        <div>
          <p>Bishe Factory</p>
          <h1>基于Vue3和Spring Boot的宿舍管理系统</h1>
        </div>
        <el-tag type="success" effect="plain">CRUD Ready</el-tag>
      </header>
      <RouterView />
    </section>
  </main>
</template>
