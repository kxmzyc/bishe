import { createRouter, createWebHistory } from 'vue-router'
import DashboardView from '@/views/DashboardView.vue'
import SysRoleView from '@/views/SysRoleView.vue'
import SysUserView from '@/views/SysUserView.vue'
import DepartmentView from '@/views/DepartmentView.vue'
import MajorView from '@/views/MajorView.vue'
import ClassInfoView from '@/views/ClassInfoView.vue'
import StudentView from '@/views/StudentView.vue'
import TeacherView from '@/views/TeacherView.vue'
import CourseView from '@/views/CourseView.vue'
import TeachingTaskView from '@/views/TeachingTaskView.vue'
import StudentScoreView from '@/views/StudentScoreView.vue'
import AcademicWarningView from '@/views/AcademicWarningView.vue'
import GpaConversionView from '@/views/GpaConversionView.vue'
import ScoreReviewWorkflowView from '@/views/ScoreReviewWorkflowView.vue'


const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'dashboard',
      component: DashboardView,
    },
    {
      path: '/sys-role',
      name: 'sysRole',
      component: SysRoleView,
    },
    {
      path: '/sys-user',
      name: 'sysUser',
      component: SysUserView,
    },
    {
      path: '/department',
      name: 'department',
      component: DepartmentView,
    },
    {
      path: '/major',
      name: 'major',
      component: MajorView,
    },
    {
      path: '/class-info',
      name: 'classInfo',
      component: ClassInfoView,
    },
    {
      path: '/student',
      name: 'student',
      component: StudentView,
    },
    {
      path: '/teacher',
      name: 'teacher',
      component: TeacherView,
    },
    {
      path: '/course',
      name: 'course',
      component: CourseView,
    },
    {
      path: '/teaching-task',
      name: 'teachingTask',
      component: TeachingTaskView,
    },
    {
      path: '/student-score',
      name: 'studentScore',
      component: StudentScoreView,
    },
    {
      path: '/feature/academic-warning',
      name: 'academicWarning',
      component: AcademicWarningView,
    },
    {
      path: '/feature/gpa-conversion',
      name: 'gpaConversion',
      component: GpaConversionView,
    },
    {
      path: '/feature/score-review-workflow',
      name: 'scoreReviewWorkflow',
      component: ScoreReviewWorkflowView,
    },
  ],
})

export default router
