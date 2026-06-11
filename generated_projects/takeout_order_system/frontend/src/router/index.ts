import { createRouter, createWebHistory } from 'vue-router'
import DashboardView from '@/views/DashboardView.vue'
import SysUserView from '@/views/SysUserView.vue'
import UserAddressView from '@/views/UserAddressView.vue'
import ShopView from '@/views/ShopView.vue'
import DishCategoryView from '@/views/DishCategoryView.vue'
import DishView from '@/views/DishView.vue'
import ShoppingCartView from '@/views/ShoppingCartView.vue'
import OrderInfoView from '@/views/OrderInfoView.vue'
import OrderItemView from '@/views/OrderItemView.vue'
import PaymentRecordView from '@/views/PaymentRecordView.vue'
import DeliveryRecordView from '@/views/DeliveryRecordView.vue'
import DishReviewView from '@/views/DishReviewView.vue'
import CartMergeRuleView from '@/views/CartMergeRuleView.vue'
import MerchantDashboardView from '@/views/MerchantDashboardView.vue'
import OrderStateMachineView from '@/views/OrderStateMachineView.vue'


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
      path: '/shop',
      name: 'shop',
      component: ShopView,
    },
    {
      path: '/dish-category',
      name: 'dishCategory',
      component: DishCategoryView,
    },
    {
      path: '/dish',
      name: 'dish',
      component: DishView,
    },
    {
      path: '/shopping-cart',
      name: 'shoppingCart',
      component: ShoppingCartView,
    },
    {
      path: '/order-info',
      name: 'orderInfo',
      component: OrderInfoView,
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
      path: '/delivery-record',
      name: 'deliveryRecord',
      component: DeliveryRecordView,
    },
    {
      path: '/dish-review',
      name: 'dishReview',
      component: DishReviewView,
    },
    {
      path: '/feature/cart-merge-rule',
      name: 'cartMergeRule',
      component: CartMergeRuleView,
    },
    {
      path: '/feature/merchant-dashboard',
      name: 'merchantDashboard',
      component: MerchantDashboardView,
    },
    {
      path: '/feature/order-state-machine',
      name: 'orderStateMachine',
      component: OrderStateMachineView,
    },
  ],
})

export default router
