import { createRouter, createWebHistory } from 'vue-router'
import DashboardView from '@/views/DashboardView.vue'
import SysUserView from '@/views/SysUserView.vue'
import UserAddressView from '@/views/UserAddressView.vue'
import BookCategoryView from '@/views/BookCategoryView.vue'
import BookView from '@/views/BookView.vue'
import BookImageView from '@/views/BookImageView.vue'
import FavoriteView from '@/views/FavoriteView.vue'
import CartItemView from '@/views/CartItemView.vue'
import TradeOrderView from '@/views/TradeOrderView.vue'
import OrderItemView from '@/views/OrderItemView.vue'
import PaymentRecordView from '@/views/PaymentRecordView.vue'
import ReviewView from '@/views/ReviewView.vue'
import BargainingWorkflowView from '@/views/BargainingWorkflowView.vue'
import BookStateTransitionsView from '@/views/BookStateTransitionsView.vue'
import UserCreditScoreView from '@/views/UserCreditScoreView.vue'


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
      path: '/user-address',
      name: 'userAddress',
      component: UserAddressView,
    },
    {
      path: '/book-category',
      name: 'bookCategory',
      component: BookCategoryView,
    },
    {
      path: '/book',
      name: 'book',
      component: BookView,
    },
    {
      path: '/book-image',
      name: 'bookImage',
      component: BookImageView,
    },
    {
      path: '/favorite',
      name: 'favorite',
      component: FavoriteView,
    },
    {
      path: '/cart-item',
      name: 'cartItem',
      component: CartItemView,
    },
    {
      path: '/trade-order',
      name: 'tradeOrder',
      component: TradeOrderView,
    },
    {
      path: '/order-item',
      name: 'orderItem',
      component: OrderItemView,
    },
    {
      path: '/payment-record',
      name: 'paymentRecord',
      component: PaymentRecordView,
    },
    {
      path: '/review',
      name: 'review',
      component: ReviewView,
    },
    {
      path: '/feature/bargaining-workflow',
      name: 'bargainingWorkflow',
      component: BargainingWorkflowView,
    },
    {
      path: '/feature/book-state-transitions',
      name: 'bookStateTransitions',
      component: BookStateTransitionsView,
    },
    {
      path: '/feature/user-credit-score',
      name: 'userCreditScore',
      component: UserCreditScoreView,
    },
  ],
})

export default router
