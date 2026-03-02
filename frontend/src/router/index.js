import { createRouter, createWebHistory } from 'vue-router'
import TestCases from '../views/TestCases.vue'
import Report from '../views/Report.vue'

const routes = [
  { path: '/', name: 'cases', component: TestCases, meta: { title: '用例管理' } },
  { path: '/records', name: 'records', component: Report, meta: { title: '执行记录' } },
  // /docs 跳转到后端 API 文档（避免 Vue Router 报 No match）
  {
    path: '/docs',
    beforeEnter() {
      window.location.href = 'http://localhost:8000/docs'
    },
    component: { template: '<div></div>' },
    meta: { title: 'API 文档' },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} - 自动化测试平台` : '自动化测试平台'
})

export default router
