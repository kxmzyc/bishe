<template>
  <main class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>基于Vue3和Spring Boot的在线考试系统</strong>
        <span>Bishe Factory</span>
      </div>
      <nav>
        <RouterLink to="/">工作台</RouterLink>
      </nav>
    </aside>
    <section class="workspace">
      <header class="topbar">
        <h1>基于Vue3和Spring Boot的在线考试系统</h1>
        <el-tag type="success" effect="plain">Vue3 Skeleton</el-tag>
      </header>
      <RouterView />
      <section class="schema-preview">
        <h2>数据模块</h2>
        <ul>
        <li>系统用户表，存储管理员、教师、学生等登录主体信息<span>sys_user</span></li>
        <li>学生班级表，存储学生所属行政班级信息<span>student_class</span></li>
        <li>考试科目表，存储题库和试卷归属的课程科目信息<span>subject</span></li>
        <li>题库题目表，存储各科目的题干、答案、难度和题型信息<span>question</span></li>
        <li>题目选项表，存储单选题和多选题的候选答案信息<span>question_option</span></li>
        <li>考试试卷表，存储试卷基本信息、总分、及格分和状态<span>exam_paper</span></li>
        <li>试卷题目关联表，维护试卷包含的题目、分值和排序<span>exam_paper_question</span></li>
        <li>考试发布表，存储一次考试的时间、试卷、发布人和状态<span>exam</span></li>
        </ul>
      </section>
    </section>
  </main>
</template>
