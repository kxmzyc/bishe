<template>
  <section class="dashboard">
    <div class="hero-panel">
      <div>
        <p>Generated Admin</p>
        <h2>基于Vue3和Spring Boot的高校失物招领平台</h2>
      </div>
      <el-tag size="large" type="success" effect="dark">Spring Boot API /api</el-tag>
    </div>
    <el-row :gutter="16" class="metric-row">
      <el-col :xs="24" :sm="8">
        <el-statistic title="数据模块" :value="11" />
      </el-col>
      <el-col :xs="24" :sm="8">
        <el-statistic title="字段总数" :value="138" />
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
        <strong>学院信息</strong>
        <span>college</span>
        <RouterLink to="/college">进入管理</RouterLink>
      </article>
      <article>
        <strong>校内地点</strong>
        <span>campus_location</span>
        <RouterLink to="/campus-location">进入管理</RouterLink>
      </article>
      <article>
        <strong>物品分类</strong>
        <span>item_category</span>
        <RouterLink to="/item-category">进入管理</RouterLink>
      </article>
      <article>
        <strong>失物发布</strong>
        <span>lost_item</span>
        <RouterLink to="/lost-item">进入管理</RouterLink>
      </article>
      <article>
        <strong>拾物发布</strong>
        <span>found_item</span>
        <RouterLink to="/found-item">进入管理</RouterLink>
      </article>
      <article>
        <strong>物品图片</strong>
        <span>item_image</span>
        <RouterLink to="/item-image">进入管理</RouterLink>
      </article>
      <article>
        <strong>认领申请</strong>
        <span>claim_application</span>
        <RouterLink to="/claim-application">进入管理</RouterLink>
      </article>
      <article>
        <strong>消息通知</strong>
        <span>message_notice</span>
        <RouterLink to="/message-notice">进入管理</RouterLink>
      </article>
      <article>
        <strong>物品评论</strong>
        <span>item_comment</span>
        <RouterLink to="/item-comment">进入管理</RouterLink>
      </article>
      <article>
        <strong>用户收藏</strong>
        <span>user_favorite</span>
        <RouterLink to="/user-favorite">进入管理</RouterLink>
      </article>
    </section>
  </section>
</template>
