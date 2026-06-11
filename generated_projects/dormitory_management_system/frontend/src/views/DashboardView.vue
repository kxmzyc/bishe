<template>
  <section class="dashboard">
    <div class="hero-panel">
      <div>
        <p>Generated Admin</p>
        <h2>基于Vue3和Spring Boot的宿舍管理系统</h2>
      </div>
      <el-tag size="large" type="success" effect="dark">Spring Boot API /api</el-tag>
    </div>
    <el-row :gutter="16" class="metric-row">
      <el-col :xs="24" :sm="8">
        <el-statistic title="数据模块" :value="12" />
      </el-col>
      <el-col :xs="24" :sm="8">
        <el-statistic title="字段总数" :value="142" />
      </el-col>
      <el-col :xs="24" :sm="8">
        <el-statistic title="CRUD 页面" :value="12" />
      </el-col>
    </el-row>
    <section class="module-grid">
      <article>
        <strong>系统用户</strong>
        <span>sys_user</span>
        <RouterLink to="/sys-user">进入管理</RouterLink>
      </article>
      <article>
        <strong>系统角色</strong>
        <span>sys_role</span>
        <RouterLink to="/sys-role">进入管理</RouterLink>
      </article>
      <article>
        <strong>用户角色关联</strong>
        <span>sys_user_role</span>
        <RouterLink to="/sys-user-role">进入管理</RouterLink>
      </article>
      <article>
        <strong>学生信息</strong>
        <span>student</span>
        <RouterLink to="/student">进入管理</RouterLink>
      </article>
      <article>
        <strong>宿舍楼</strong>
        <span>dorm_building</span>
        <RouterLink to="/dorm-building">进入管理</RouterLink>
      </article>
      <article>
        <strong>宿舍房间</strong>
        <span>dorm_room</span>
        <RouterLink to="/dorm-room">进入管理</RouterLink>
      </article>
      <article>
        <strong>宿舍床位</strong>
        <span>dorm_bed</span>
        <RouterLink to="/dorm-bed">进入管理</RouterLink>
      </article>
      <article>
        <strong>住宿记录</strong>
        <span>accommodation_record</span>
        <RouterLink to="/accommodation-record">进入管理</RouterLink>
      </article>
      <article>
        <strong>报修工单</strong>
        <span>repair_order</span>
        <RouterLink to="/repair-order">进入管理</RouterLink>
      </article>
      <article>
        <strong>访客登记</strong>
        <span>visitor_record</span>
        <RouterLink to="/visitor-record">进入管理</RouterLink>
      </article>
      <article>
        <strong>费用账单</strong>
        <span>fee_bill</span>
        <RouterLink to="/fee-bill">进入管理</RouterLink>
      </article>
      <article>
        <strong>公告通知</strong>
        <span>notice</span>
        <RouterLink to="/notice">进入管理</RouterLink>
      </article>
    </section>
  </section>
</template>
