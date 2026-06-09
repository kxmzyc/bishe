<template>
  <main class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>基于Vue3和Spring Boot的医院预约挂号系统</strong>
        <span>Bishe Factory</span>
      </div>
      <nav>
        <RouterLink to="/">工作台</RouterLink>
      </nav>
    </aside>
    <section class="workspace">
      <header class="topbar">
        <h1>基于Vue3和Spring Boot的医院预约挂号系统</h1>
        <el-tag type="success" effect="plain">Vue3 Skeleton</el-tag>
      </header>
      <RouterView />
      <section class="schema-preview">
        <h2>数据模块</h2>
        <ul>
        <li>系统用户表，存储管理员、医生、患者的统一登录账号信息<span>sys_user</span></li>
        <li>患者档案表，存储患者实名认证和基础健康档案信息<span>patient</span></li>
        <li>医院科室表，维护医院科室层级和基础信息<span>department</span></li>
        <li>医生信息表，存储医生所属科室、职称、挂号费和出诊状态<span>doctor</span></li>
        <li>医生排班表，定义医生在指定日期和时段的出诊计划<span>doctor_schedule</span></li>
        <li>排班号源时段表，将医生排班拆分为可预约的具体时间段<span>schedule_slot</span></li>
        <li>预约挂号表，记录患者对医生排班号源的预约信息<span>appointment</span></li>
        <li>电子病历表，记录医生接诊后的诊断和处理意见<span>medical_record</span></li>
        </ul>
      </section>
    </section>
  </main>
</template>
