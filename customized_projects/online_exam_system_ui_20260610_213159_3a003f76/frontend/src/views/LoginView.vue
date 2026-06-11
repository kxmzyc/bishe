<template>
  <main class="login-page split-brand-login">
    <section class="login-brand-panel">
      <p>GRADUATION PROJECT</p>
      <h1>智慧在线考试平台 UI 版</h1>
      <span>Vue3 + Spring Boot delivery console</span>
    </section>
    <section class="login-card">
      <p>ACCOUNT</p>
      <h2>系统登录</h2>
      <el-form label-position="top">
        <el-form-item label="用户名">
          <el-input placeholder="admin" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input placeholder="password" type="password" show-password />
        </el-form-item>
        <el-button type="primary">进入系统</el-button>
      </el-form>
    </section>
  </main>
</template>
