import { createRouter, createWebHistory } from 'vue-router'
import DashboardView from '@/views/DashboardView.vue'
import LoginView from '@/views/LoginView.vue'
import SysUserView from '@/views/SysUserView.vue'
import StudentClassView from '@/views/StudentClassView.vue'
import SubjectView from '@/views/SubjectView.vue'
import QuestionView from '@/views/QuestionView.vue'
import QuestionOptionView from '@/views/QuestionOptionView.vue'
import ExamPaperView from '@/views/ExamPaperView.vue'
import PaperComposeView from '@/views/PaperComposeView.vue'
import ExamPaperQuestionView from '@/views/ExamPaperQuestionView.vue'
import ExamView from '@/views/ExamView.vue'
import ExamPublishView from '@/views/ExamPublishView.vue'
import ExamStudentView from '@/views/ExamStudentView.vue'
import ExamRecordView from '@/views/ExamRecordView.vue'
import ScoreStatView from '@/views/ScoreStatView.vue'
import AnswerRecordView from '@/views/AnswerRecordView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: LoginView,
    },
    {
      path: '/',
      name: 'dashboard',
      component: DashboardView,
    },
    {
      path: '/sys-user',
      name: 'sysUser',
      component: SysUserView,
    },
    {
      path: '/student-class',
      name: 'studentClass',
      component: StudentClassView,
    },
    {
      path: '/subject',
      name: 'subject',
      component: SubjectView,
    },
    {
      path: '/question',
      name: 'question',
      component: QuestionView,
    },
    {
      path: '/question-option',
      name: 'questionOption',
      component: QuestionOptionView,
    },
    {
      path: '/exam-paper',
      name: 'examPaper',
      component: ExamPaperView,
    },
    {
      path: '/paper-compose',
      name: 'paperCompose',
      component: PaperComposeView,
    },
    {
      path: '/exam-paper-question',
      name: 'examPaperQuestion',
      component: ExamPaperQuestionView,
    },
    {
      path: '/exam',
      name: 'exam',
      component: ExamView,
    },
    {
      path: '/exam-publish',
      name: 'examPublish',
      component: ExamPublishView,
    },
    {
      path: '/exam-student',
      name: 'examStudent',
      component: ExamStudentView,
    },
    {
      path: '/exam-record',
      name: 'examRecord',
      component: ExamRecordView,
    },
    {
      path: '/score-stat',
      name: 'scoreStat',
      component: ScoreStatView,
    },
    {
      path: '/answer-record',
      name: 'answerRecord',
      component: AnswerRecordView,
    },
  ],
})

export default router
