import { createRouter, createWebHistory } from 'vue-router'
import DashboardView from '@/views/DashboardView.vue'
import CampusUserView from '@/views/CampusUserView.vue'
import ForumCategoryView from '@/views/ForumCategoryView.vue'
import ForumPostView from '@/views/ForumPostView.vue'
import ForumCommentView from '@/views/ForumCommentView.vue'
import PostLikeView from '@/views/PostLikeView.vue'
import CommentLikeView from '@/views/CommentLikeView.vue'
import PostFavoriteView from '@/views/PostFavoriteView.vue'
import UserFollowView from '@/views/UserFollowView.vue'
import ForumReportView from '@/views/ForumReportView.vue'
import ForumNotificationView from '@/views/ForumNotificationView.vue'
import BoardGovernanceView from '@/views/BoardGovernanceView.vue'
import PostPopularityScoreView from '@/views/PostPopularityScoreView.vue'
import ReportReviewWorkflowView from '@/views/ReportReviewWorkflowView.vue'


const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'dashboard',
      component: DashboardView,
    },
    {
      path: '/campus-user',
      name: 'campusUser',
      component: CampusUserView,
    },
    {
      path: '/forum-category',
      name: 'forumCategory',
      component: ForumCategoryView,
    },
    {
      path: '/forum-post',
      name: 'forumPost',
      component: ForumPostView,
    },
    {
      path: '/forum-comment',
      name: 'forumComment',
      component: ForumCommentView,
    },
    {
      path: '/post-like',
      name: 'postLike',
      component: PostLikeView,
    },
    {
      path: '/comment-like',
      name: 'commentLike',
      component: CommentLikeView,
    },
    {
      path: '/post-favorite',
      name: 'postFavorite',
      component: PostFavoriteView,
    },
    {
      path: '/user-follow',
      name: 'userFollow',
      component: UserFollowView,
    },
    {
      path: '/forum-report',
      name: 'forumReport',
      component: ForumReportView,
    },
    {
      path: '/forum-notification',
      name: 'forumNotification',
      component: ForumNotificationView,
    },
    {
      path: '/feature/board-governance',
      name: 'boardGovernance',
      component: BoardGovernanceView,
    },
    {
      path: '/feature/post-popularity-score',
      name: 'postPopularityScore',
      component: PostPopularityScoreView,
    },
    {
      path: '/feature/report-review-workflow',
      name: 'reportReviewWorkflow',
      component: ReportReviewWorkflowView,
    },
  ],
})

export default router
