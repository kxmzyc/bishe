import { createRouter, createWebHistory } from 'vue-router'
import DashboardView from '@/views/DashboardView.vue'
import SysUserView from '@/views/SysUserView.vue'
import SysRoleView from '@/views/SysRoleView.vue'
import SysUserRoleView from '@/views/SysUserRoleView.vue'
import StudentView from '@/views/StudentView.vue'
import DormBuildingView from '@/views/DormBuildingView.vue'
import DormRoomView from '@/views/DormRoomView.vue'
import DormBedView from '@/views/DormBedView.vue'
import AccommodationRecordView from '@/views/AccommodationRecordView.vue'
import RepairOrderView from '@/views/RepairOrderView.vue'
import VisitorRecordView from '@/views/VisitorRecordView.vue'
import FeeBillView from '@/views/FeeBillView.vue'
import NoticeView from '@/views/NoticeView.vue'
import BedAllocationRuleView from '@/views/BedAllocationRuleView.vue'
import HygieneScoreRankingView from '@/views/HygieneScoreRankingView.vue'
import RepairTicketWorkflowView from '@/views/RepairTicketWorkflowView.vue'


const router = createRouter({
  history: createWebHistory(),
  routes: [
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
      path: '/sys-role',
      name: 'sysRole',
      component: SysRoleView,
    },
    {
      path: '/sys-user-role',
      name: 'sysUserRole',
      component: SysUserRoleView,
    },
    {
      path: '/student',
      name: 'student',
      component: StudentView,
    },
    {
      path: '/dorm-building',
      name: 'dormBuilding',
      component: DormBuildingView,
    },
    {
      path: '/dorm-room',
      name: 'dormRoom',
      component: DormRoomView,
    },
    {
      path: '/dorm-bed',
      name: 'dormBed',
      component: DormBedView,
    },
    {
      path: '/accommodation-record',
      name: 'accommodationRecord',
      component: AccommodationRecordView,
    },
    {
      path: '/repair-order',
      name: 'repairOrder',
      component: RepairOrderView,
    },
    {
      path: '/visitor-record',
      name: 'visitorRecord',
      component: VisitorRecordView,
    },
    {
      path: '/fee-bill',
      name: 'feeBill',
      component: FeeBillView,
    },
    {
      path: '/notice',
      name: 'notice',
      component: NoticeView,
    },
    {
      path: '/feature/bed-allocation-rule',
      name: 'bedAllocationRule',
      component: BedAllocationRuleView,
    },
    {
      path: '/feature/hygiene-score-ranking',
      name: 'hygieneScoreRanking',
      component: HygieneScoreRankingView,
    },
    {
      path: '/feature/repair-ticket-workflow',
      name: 'repairTicketWorkflow',
      component: RepairTicketWorkflowView,
    },
  ],
})

export default router
