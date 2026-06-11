<template>
  <section class="dashboard">
    <div class="hero-panel">
      <div>
        <p>Generated Admin</p>
        <h2>基于Vue3和Spring Boot的社团活动模板模式复验系统</h2>
      </div>
      <el-tag size="large" type="success" effect="dark">Spring Boot API /api</el-tag>
    </div>
    <el-row :gutter="16" class="metric-row">
      <el-col :xs="24" :sm="8">
        <el-statistic title="数据模块" :value="11" />
      </el-col>
      <el-col :xs="24" :sm="8">
        <el-statistic title="字段总数" :value="131" />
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
        <strong>学生班级</strong>
        <span>student_class</span>
        <RouterLink to="/student-class">进入管理</RouterLink>
      </article>
      <article>
        <strong>考试科目</strong>
        <span>subject</span>
        <RouterLink to="/subject">进入管理</RouterLink>
      </article>
      <article>
        <strong>题库题目</strong>
        <span>question</span>
        <RouterLink to="/question">进入管理</RouterLink>
      </article>
      <article>
        <strong>题目选项</strong>
        <span>question_option</span>
        <RouterLink to="/question-option">进入管理</RouterLink>
      </article>
      <article>
        <strong>考试试卷</strong>
        <span>exam_paper</span>
        <RouterLink to="/exam-paper">进入管理</RouterLink>
      </article>
      <article>
        <strong>试卷题目关联</strong>
        <span>exam_paper_question</span>
        <RouterLink to="/exam-paper-question">进入管理</RouterLink>
      </article>
      <article>
        <strong>考试发布</strong>
        <span>exam</span>
        <RouterLink to="/exam">进入管理</RouterLink>
      </article>
      <article>
        <strong>考试考生</strong>
        <span>exam_student</span>
        <RouterLink to="/exam-student">进入管理</RouterLink>
      </article>
      <article>
        <strong>学生考试记录</strong>
        <span>exam_record</span>
        <RouterLink to="/exam-record">进入管理</RouterLink>
      </article>
      <article>
        <strong>学生答题记录</strong>
        <span>answer_record</span>
        <RouterLink to="/answer-record">进入管理</RouterLink>
      </article>
    </section>
  </section>
</template>
