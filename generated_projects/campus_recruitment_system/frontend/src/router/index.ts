import { createRouter, createWebHistory } from 'vue-router'
import DashboardView from '@/views/DashboardView.vue'
import SysRoleView from '@/views/SysRoleView.vue'
import SysUserView from '@/views/SysUserView.vue'
import StudentProfileView from '@/views/StudentProfileView.vue'
import EnterpriseProfileView from '@/views/EnterpriseProfileView.vue'
import RecruiterProfileView from '@/views/RecruiterProfileView.vue'
import JobPositionView from '@/views/JobPositionView.vue'
import ResumeView from '@/views/ResumeView.vue'
import JobApplicationView from '@/views/JobApplicationView.vue'
import InterviewScheduleView from '@/views/InterviewScheduleView.vue'
import OfferRecordView from '@/views/OfferRecordView.vue'
import JobFairView from '@/views/JobFairView.vue'
import JobFairRegistrationView from '@/views/JobFairRegistrationView.vue'
import NotificationMessageView from '@/views/NotificationMessageView.vue'
import ApplicationStateMachineView from '@/views/ApplicationStateMachineView.vue'
import InterviewSchedulingThatRejectsDuplicateTimeSlotsView from '@/views/InterviewSchedulingThatRejectsDuplicateTimeSlotsView.vue'
import ResumeMatchScoreView from '@/views/ResumeMatchScoreView.vue'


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
      path: '/student-profile',
      name: 'studentProfile',
      component: StudentProfileView,
    },
    {
      path: '/enterprise-profile',
      name: 'enterpriseProfile',
      component: EnterpriseProfileView,
    },
    {
      path: '/recruiter-profile',
      name: 'recruiterProfile',
      component: RecruiterProfileView,
    },
    {
      path: '/job-position',
      name: 'jobPosition',
      component: JobPositionView,
    },
    {
      path: '/resume',
      name: 'resume',
      component: ResumeView,
    },
    {
      path: '/job-application',
      name: 'jobApplication',
      component: JobApplicationView,
    },
    {
      path: '/interview-schedule',
      name: 'interviewSchedule',
      component: InterviewScheduleView,
    },
    {
      path: '/offer-record',
      name: 'offerRecord',
      component: OfferRecordView,
    },
    {
      path: '/job-fair',
      name: 'jobFair',
      component: JobFairView,
    },
    {
      path: '/job-fair-registration',
      name: 'jobFairRegistration',
      component: JobFairRegistrationView,
    },
    {
      path: '/notification-message',
      name: 'notificationMessage',
      component: NotificationMessageView,
    },
    {
      path: '/feature/application-state-machine',
      name: 'applicationStateMachine',
      component: ApplicationStateMachineView,
    },
    {
      path: '/feature/interview-scheduling-that-rejects-duplicate-time-slots',
      name: 'interviewSchedulingThatRejectsDuplicateTimeSlots',
      component: InterviewSchedulingThatRejectsDuplicateTimeSlotsView,
    },
    {
      path: '/feature/resume-match-score',
      name: 'resumeMatchScore',
      component: ResumeMatchScoreView,
    },
  ],
})

export default router
