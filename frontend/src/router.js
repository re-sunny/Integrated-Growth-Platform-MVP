import { createRouter, createWebHistory } from 'vue-router'

import DashboardPage from './pages/DashboardPage.vue'
import OperationsPage from './pages/OperationsPage.vue'
import DataStudioPage from './pages/DataStudioPage.vue'

const routes = [
  { path: '/', redirect: '/dashboard' },
  { path: '/dashboard', component: DashboardPage },
  { path: '/operations', component: OperationsPage },
  { path: '/data-studio', component: DataStudioPage },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
