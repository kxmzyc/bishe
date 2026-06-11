<template>
  <section class="dashboard">
    <div class="hero-panel">
      <div>
        <p>Generated Admin</p>
        <h2>基于Vue3和Spring Boot的医院预约挂号系统</h2>
      </div>
      <el-tag size="large" type="success" effect="dark">Spring Boot API /api</el-tag>
    </div>
    <el-row :gutter="16" class="metric-row">
      <el-col :xs="24" :sm="8">
        <el-statistic title="数据模块" :value="11" />
      </el-col>
      <el-col :xs="24" :sm="8">
        <el-statistic title="字段总数" :value="158" />
      </el-col>
      <el-col :xs="24" :sm="8">
        <el-statistic title="CRUD 页面" :value="11" />
      </el-col>
    </el-row>
    <section class="module-grid">
      <article>
        <strong>系统用户</strong>
        <span>sys_user</span>
        <RouterLink to="/sys-user">进入管理</RouterLink>
      </article>
      <article>
        <strong>患者档案</strong>
        <span>patient</span>
        <RouterLink to="/patient">进入管理</RouterLink>
      </article>
      <article>
        <strong>医院科室</strong>
        <span>department</span>
        <RouterLink to="/department">进入管理</RouterLink>
      </article>
      <article>
        <strong>医生信息</strong>
        <span>doctor</span>
        <RouterLink to="/doctor">进入管理</RouterLink>
      </article>
      <article>
        <strong>医生排班</strong>
        <span>doctor_schedule</span>
        <RouterLink to="/doctor-schedule">进入管理</RouterLink>
      </article>
      <article>
        <strong>排班号源时段</strong>
        <span>schedule_slot</span>
        <RouterLink to="/schedule-slot">进入管理</RouterLink>
      </article>
      <article>
        <strong>预约挂号</strong>
        <span>appointment</span>
        <RouterLink to="/appointment">进入管理</RouterLink>
      </article>
      <article>
        <strong>电子病历</strong>
        <span>medical_record</span>
        <RouterLink to="/medical-record">进入管理</RouterLink>
      </article>
      <article>
        <strong>药品字典</strong>
        <span>medicine</span>
        <RouterLink to="/medicine">进入管理</RouterLink>
      </article>
      <article>
        <strong>处方主</strong>
        <span>prescription</span>
        <RouterLink to="/prescription">进入管理</RouterLink>
      </article>
      <article>
        <strong>处方明细</strong>
        <span>prescription_item</span>
        <RouterLink to="/prescription-item">进入管理</RouterLink>
      </article>
    </section>
  </section>
</template>
