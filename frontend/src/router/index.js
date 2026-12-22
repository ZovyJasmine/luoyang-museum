import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', name: 'home', component: () => import('@/views/HomeView.vue') },
  { path: '/relics', name: 'relics', component: () => import('@/views/RelicListView.vue') },
  { path: '/relics/:id', name: 'relic-detail', component: () => import('@/views/RelicDetailView.vue') },
  { path: '/map', name: 'map', component: () => import('@/views/MapView.vue') },
  { path: '/timeline', name: 'timeline', component: () => import('@/views/TimelineView.vue') },
  { path: '/recognize', name: 'recognize', component: () => import('@/views/RecognizeView.vue') },
  { path: '/favorites', name: 'favorites', component: () => import('@/views/FavoritesView.vue') },
  { path: '/admin/login', name: 'admin-login', component: () => import('@/views/admin/AdminLogin.vue') },
  {
    path: '/admin',
    component: () => import('@/views/admin/AdminLayout.vue'),
    meta: { admin: true },
    children: [
      { path: '', redirect: '/admin/dashboard' },
      { path: 'dashboard', name: 'admin-dashboard', component: () => import('@/views/admin/AdminDashboard.vue') },
      { path: 'relics', name: 'admin-relics', component: () => import('@/views/admin/AdminRelicList.vue') },
      { path: 'relics/new', name: 'admin-relic-new', component: () => import('@/views/admin/AdminRelicEdit.vue') },
      { path: 'relics/:id/edit', name: 'admin-relic-edit', component: () => import('@/views/admin/AdminRelicEdit.vue') },
      { path: 'categories', name: 'admin-categories', component: () => import('@/views/admin/AdminCategory.vue') },
      { path: 'users', name: 'admin-users', component: () => import('@/views/admin/AdminUserList.vue') },
      { path: 'accounts', name: 'admin-accounts', component: () => import('@/views/admin/AdminAccountList.vue') },
      { path: 'logs', name: 'admin-logs', component: () => import('@/views/admin/AdminLogList.vue') }
    ]
  },
  { path: '/:pathMatch(.*)*', redirect: '/' }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 })
})

router.beforeEach((to) => {
  if (to.meta.admin && !localStorage.getItem('admin_token')) {
    return { name: 'admin-login', query: { redirect: to.fullPath } }
  }
  // 用户管理只对超级管理员开放；内容管理员即使手敲地址也进不来
  const role = localStorage.getItem('admin_role') || 'SUPER'
  const adminOnly = ['/admin/users', '/admin/accounts', '/admin/logs']
  if (adminOnly.some((p) => to.path.startsWith(p)) && role !== 'ADMIN' && role !== 'SUPER') {
    return { path: '/admin/dashboard' }
  }
})

export default router
