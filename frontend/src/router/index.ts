import { createRouter, createWebHistory } from 'vue-router'
import LandingPage from '../views/LandingPage.vue'
import AdminDashboard from '../views/admin/AdminDashboard.vue'
import ManagerDashboard from '../views/manager/ManagerDashboard.vue'

const routes = [
  {
    path: '/',
    name: 'Landing',
    component: LandingPage
  },
  {
    path: '/admin',
    name: 'Admin',
    component: AdminDashboard
  },
  {
    path: '/manager',
    name: 'Manager',
    component: ManagerDashboard
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router