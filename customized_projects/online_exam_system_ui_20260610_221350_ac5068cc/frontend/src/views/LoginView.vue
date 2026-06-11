<template>
  <main class="login-page terminal-login">
    <section class="terminal-card">
      <p class="terminal-kicker">admin@delivery:~$ login</p>
      <h1>订单中心 UI 定制系统</h1>
      <el-form label-position="top">
        <el-form-item label="operator">
          <el-input placeholder="admin" />
        </el-form-item>
        <el-form-item label="secret">
          <el-input placeholder="password" type="password" show-password />
        </el-form-item>
        <el-button type="primary">AUTHENTICATE</el-button>
      </el-form>
    </section>
  </main>
</template>
