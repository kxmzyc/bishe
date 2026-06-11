<template>
  <main class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>基于Vue3和Spring Boot的医院预约挂号系统</strong>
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
        <RouterLink to="/patient">
          <span>患者档案</span>
          <small>patient</small>
        </RouterLink>
        <RouterLink to="/department">
          <span>医院科室</span>
          <small>department</small>
        </RouterLink>
        <RouterLink to="/doctor">
          <span>医生信息</span>
          <small>doctor</small>
        </RouterLink>
        <RouterLink to="/doctor-schedule">
          <span>医生排班</span>
          <small>doctor_schedule</small>
        </RouterLink>
        <RouterLink to="/schedule-slot">
          <span>排班号源时段</span>
          <small>schedule_slot</small>
        </RouterLink>
        <RouterLink to="/appointment">
          <span>预约挂号</span>
          <small>appointment</small>
        </RouterLink>
        <RouterLink to="/medical-record">
          <span>电子病历</span>
          <small>medical_record</small>
        </RouterLink>
        <RouterLink to="/medicine">
          <span>药品字典</span>
          <small>medicine</small>
        </RouterLink>
        <RouterLink to="/prescription">
          <span>处方主</span>
          <small>prescription</small>
        </RouterLink>
        <RouterLink to="/prescription-item">
          <span>处方明细</span>
          <small>prescription_item</small>
        </RouterLink>
      </nav>
    </aside>
    <section class="workspace">
      <header class="topbar">
        <div>
          <p>Bishe Factory</p>
          <h1>基于Vue3和Spring Boot的医院预约挂号系统</h1>
        </div>
        <el-tag type="success" effect="plain">CRUD Ready</el-tag>
      </header>
      <RouterView />
    </section>
  </main>
</template>
