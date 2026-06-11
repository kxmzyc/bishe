<template>
  <main class="app-shell layout-topnav">
    <header class="top-nav-shell">
      <div class="brand top-brand">
        <strong>智慧在线考试平台 UI 版</strong>
        <span>Vue3 Admin Delivery</span>
      </div>
      <nav class="top-nav">
        <RouterLink to="/login">
          <span>登录页</span>
          <small>login</small>
        </RouterLink>
<RouterLink to="/">
          <span>工作台</span>
          <small>dashboard</small>
        </RouterLink>
        <RouterLink to="/sys-user">
          <span>系统用户</span>
          <small>sys_user</small>
        </RouterLink>
        <RouterLink to="/student-class">
          <span>学生班级</span>
          <small>student_class</small>
        </RouterLink>
        <RouterLink to="/subject">
          <span>考试科目</span>
          <small>subject</small>
        </RouterLink>
        <RouterLink to="/question">
          <span>题库题目</span>
          <small>question</small>
        </RouterLink>
        <RouterLink to="/question-option">
          <span>题目选项</span>
          <small>question_option</small>
        </RouterLink>
        <RouterLink to="/exam-paper">
          <span>考试试卷</span>
          <small>exam_paper</small>
        </RouterLink>
        <RouterLink to="/paper-compose">
          <span>组卷工作台</span>
          <small>compose</small>
        </RouterLink>
        <RouterLink to="/exam-paper-question">
          <span>试卷题目关联</span>
          <small>exam_paper_question</small>
        </RouterLink>
        <RouterLink to="/exam">
          <span>考试发布</span>
          <small>exam</small>
        </RouterLink>
        <RouterLink to="/exam-publish">
          <span>发布向导</span>
          <small>publish</small>
        </RouterLink>
        <RouterLink to="/exam-student">
          <span>考试考生</span>
          <small>exam_student</small>
        </RouterLink>
        <RouterLink to="/exam-record">
          <span>学生考试记录</span>
          <small>exam_record</small>
        </RouterLink>
        <RouterLink to="/score-stat">
          <span>成绩统计</span>
          <small>score_stat</small>
        </RouterLink>
        <RouterLink to="/answer-record">
          <span>学生答题记录</span>
          <small>answer_record</small>
        </RouterLink>
      </nav>
    </header>
    <section class="workspace">
      <header class="topbar">
        <div>
          <p>Order Console Delivery</p>
          <h1>智慧在线考试平台 UI 版</h1>
        </div>
        <el-tag type="success" effect="plain">Styled</el-tag>
      </header>
      <RouterView />
    </section>
  </main>
</template>
