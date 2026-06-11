<template>
  <main class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>基于Vue3和Spring Boot的高校失物招领平台</strong>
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
        <RouterLink to="/college">
          <span>学院信息</span>
          <small>college</small>
        </RouterLink>
        <RouterLink to="/campus-location">
          <span>校内地点</span>
          <small>campus_location</small>
        </RouterLink>
        <RouterLink to="/item-category">
          <span>物品分类</span>
          <small>item_category</small>
        </RouterLink>
        <RouterLink to="/lost-item">
          <span>失物发布</span>
          <small>lost_item</small>
        </RouterLink>
        <RouterLink to="/found-item">
          <span>拾物发布</span>
          <small>found_item</small>
        </RouterLink>
        <RouterLink to="/item-image">
          <span>物品图片</span>
          <small>item_image</small>
        </RouterLink>
        <RouterLink to="/claim-application">
          <span>认领申请</span>
          <small>claim_application</small>
        </RouterLink>
        <RouterLink to="/message-notice">
          <span>消息通知</span>
          <small>message_notice</small>
        </RouterLink>
        <RouterLink to="/item-comment">
          <span>物品评论</span>
          <small>item_comment</small>
        </RouterLink>
        <RouterLink to="/user-favorite">
          <span>用户收藏</span>
          <small>user_favorite</small>
        </RouterLink>
      </nav>
    </aside>
    <section class="workspace">
      <header class="topbar">
        <div>
          <p>Bishe Factory</p>
          <h1>基于Vue3和Spring Boot的高校失物招领平台</h1>
        </div>
        <el-tag type="success" effect="plain">CRUD Ready</el-tag>
      </header>
      <RouterView />
    </section>
  </main>
</template>
