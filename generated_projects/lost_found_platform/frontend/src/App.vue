<template>
  <main class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>基于Vue3和Spring Boot的高校失物招领平台</strong>
        <span>Bishe Factory</span>
      </div>
      <nav>
        <RouterLink to="/">工作台</RouterLink>
      </nav>
    </aside>
    <section class="workspace">
      <header class="topbar">
        <h1>基于Vue3和Spring Boot的高校失物招领平台</h1>
        <el-tag type="success" effect="plain">Vue3 Skeleton</el-tag>
      </header>
      <RouterView />
      <section class="schema-preview">
        <h2>数据模块</h2>
        <ul>
        <li>系统用户表，存储学生、教师、后勤和管理员账号信息<span>sys_user</span></li>
        <li>学院信息表，维护高校学院或部门基础数据<span>college</span></li>
        <li>校内地点表，维护失物或拾物发生地点的标准化信息<span>campus_location</span></li>
        <li>物品分类表，维护失物和拾物的统一分类体系<span>item_category</span></li>
        <li>失物发布表，存储用户丢失物品的寻物信息<span>lost_item</span></li>
        <li>拾物发布表，存储用户拾到物品的招领信息<span>found_item</span></li>
        <li>物品图片表，统一存储失物和拾物相关图片<span>item_image</span></li>
        <li>认领申请表，记录失主对拾物信息发起的认领流程<span>claim_application</span></li>
        </ul>
      </section>
    </section>
  </main>
</template>
