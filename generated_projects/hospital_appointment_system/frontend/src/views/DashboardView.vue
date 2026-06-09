<template>
  <section class="dashboard">
    <el-row :gutter="16">
      <el-col :span="8">
        <el-statistic title="系统模块" :value="11" />
      </el-col>
      <el-col :span="8">
        <el-statistic title="后端接口前缀" value="/api" />
      </el-col>
      <el-col :span="8">
        <el-statistic title="工程状态" value="Skeleton" />
      </el-col>
    </el-row>
    <el-empty description="基于Vue3和Spring Boot的医院预约挂号系统 前端 CRUD 页面待生成" />
  </section>
</template>
