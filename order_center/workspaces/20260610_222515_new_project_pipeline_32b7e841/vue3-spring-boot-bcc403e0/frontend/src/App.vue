<template>
  <main class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>基于Vue3和Spring Boot的社团活动模板模式复验系统</strong>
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
    </aside>
    <section class="workspace">
      <header class="topbar">
        <div>
          <p>Bishe Factory</p>
          <h1>基于Vue3和Spring Boot的社团活动模板模式复验系统</h1>
        </div>
        <el-tag type="success" effect="plain">CRUD Ready</el-tag>
      </header>
      <RouterView />
    </section>
  </main>
</template>
