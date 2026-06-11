import { createRouter, createWebHistory } from 'vue-router'
import DashboardView from '@/views/DashboardView.vue'
import SysUserView from '@/views/SysUserView.vue'
import SysRoleView from '@/views/SysRoleView.vue'
import SysUserRoleView from '@/views/SysUserRoleView.vue'
import BookCategoryView from '@/views/BookCategoryView.vue'
import PublisherView from '@/views/PublisherView.vue'
import BookView from '@/views/BookView.vue'
import BookCopyView from '@/views/BookCopyView.vue'
import BorrowRecordView from '@/views/BorrowRecordView.vue'
import ReservationView from '@/views/ReservationView.vue'
import FineRecordView from '@/views/FineRecordView.vue'
import AnnouncementView from '@/views/AnnouncementView.vue'
import BorrowingRuleValidationView from '@/views/BorrowingRuleValidationView.vue'
import OverdueCalculationView from '@/views/OverdueCalculationView.vue'
import ReservationQueueSortedView from '@/views/ReservationQueueSortedView.vue'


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
      path: '/book-category',
      name: 'bookCategory',
      component: BookCategoryView,
    },
    {
      path: '/publisher',
      name: 'publisher',
      component: PublisherView,
    },
    {
      path: '/book',
      name: 'book',
      component: BookView,
    },
    {
      path: '/book-copy',
      name: 'bookCopy',
      component: BookCopyView,
    },
    {
      path: '/borrow-record',
      name: 'borrowRecord',
      component: BorrowRecordView,
    },
    {
      path: '/reservation',
      name: 'reservation',
      component: ReservationView,
    },
    {
      path: '/fine-record',
      name: 'fineRecord',
      component: FineRecordView,
    },
    {
      path: '/announcement',
      name: 'announcement',
      component: AnnouncementView,
    },
    {
      path: '/feature/borrowing-rule-validation',
      name: 'borrowingRuleValidation',
      component: BorrowingRuleValidationView,
    },
    {
      path: '/feature/overdue-calculation',
      name: 'overdueCalculation',
      component: OverdueCalculationView,
    },
    {
      path: '/feature/reservation-queue-sorted',
      name: 'reservationQueueSorted',
      component: ReservationQueueSortedView,
    },
  ],
})

export default router
