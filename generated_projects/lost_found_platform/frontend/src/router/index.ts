import { createRouter, createWebHistory } from 'vue-router'
import DashboardView from '@/views/DashboardView.vue'
import SysUserView from '@/views/SysUserView.vue'
import CollegeView from '@/views/CollegeView.vue'
import CampusLocationView from '@/views/CampusLocationView.vue'
import ItemCategoryView from '@/views/ItemCategoryView.vue'
import LostItemView from '@/views/LostItemView.vue'
import FoundItemView from '@/views/FoundItemView.vue'
import ItemImageView from '@/views/ItemImageView.vue'
import ClaimApplicationView from '@/views/ClaimApplicationView.vue'
import MessageNoticeView from '@/views/MessageNoticeView.vue'
import ItemCommentView from '@/views/ItemCommentView.vue'
import UserFavoriteView from '@/views/UserFavoriteView.vue'
import CampusLocationFiltersView from '@/views/CampusLocationFiltersView.vue'
import ClaimReviewStatesView from '@/views/ClaimReviewStatesView.vue'
import LostFoundMatchingView from '@/views/LostFoundMatchingView.vue'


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
      path: '/college',
      name: 'college',
      component: CollegeView,
    },
    {
      path: '/campus-location',
      name: 'campusLocation',
      component: CampusLocationView,
    },
    {
      path: '/item-category',
      name: 'itemCategory',
      component: ItemCategoryView,
    },
    {
      path: '/lost-item',
      name: 'lostItem',
      component: LostItemView,
    },
    {
      path: '/found-item',
      name: 'foundItem',
      component: FoundItemView,
    },
    {
      path: '/item-image',
      name: 'itemImage',
      component: ItemImageView,
    },
    {
      path: '/claim-application',
      name: 'claimApplication',
      component: ClaimApplicationView,
    },
    {
      path: '/message-notice',
      name: 'messageNotice',
      component: MessageNoticeView,
    },
    {
      path: '/item-comment',
      name: 'itemComment',
      component: ItemCommentView,
    },
    {
      path: '/user-favorite',
      name: 'userFavorite',
      component: UserFavoriteView,
    },
    {
      path: '/feature/campus-location-filters',
      name: 'campusLocationFilters',
      component: CampusLocationFiltersView,
    },
    {
      path: '/feature/claim-review-states',
      name: 'claimReviewStates',
      component: ClaimReviewStatesView,
    },
    {
      path: '/feature/lost-found-matching',
      name: 'lostFoundMatching',
      component: LostFoundMatchingView,
    },
  ],
})

export default router
