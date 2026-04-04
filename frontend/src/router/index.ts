import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'


const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'landing',
      component: () => import('../views/LandingPage.vue'),
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/Login.vue'),
    },
    {
      path: '/admin',
      name: 'admin',
      component: () => import('../views/admin/AdminDashboard.vue'),
      meta: { requiresAuth: true, role: 'admin' },
    },
    {
      path: '/manager',
      name: 'manager',
      component: () => import('../views/manager/ManagerDashboard.vue'),
      meta: { requiresAuth: true, role: 'manager' },
    },
    {
      path: '/waiter',
      name: 'waiter',
      component: () => import('../views/waiter/WaiterDashboard.vue'),
      meta: { requiresAuth: true, role: 'wait_staff' },
    },
    {
      path: '/kitchen',
      name: 'kitchen',
      component: () => import('../views/kitchen/KitchenDisplay.vue'),
      meta: { requiresAuth: true, role: 'kitchen_staff' },
    },
    {
      path: '/billing',
      name: 'billing',
      component: () => import('../views/billing/BillingSystem.vue'),
      meta: { requiresAuth: true, role: 'biller' },
    },
    
  ],
})

router.beforeEach((to) => {
  const auth = useAuthStore()

  if (to.meta.requiresAuth) {
    if (!auth.isLoggedIn) return { name: 'login' }

    // Role mismatch — send to correct dashboard
    if (to.meta.role && to.meta.role !== auth.role) {
      if (auth.isAdmin)   return { name: 'admin' }
      if (auth.isManager) return { name: 'manager' }
      if (auth.isWaiter)  return { name: 'waiter' }
      if (auth.isKitchen) return { name: 'kitchen' }
      if (auth.isBiller)  return { name: 'billing' }
    }
  }

  // Already logged in — skip login page
  if (to.name === 'login' && auth.isLoggedIn) {
    if (auth.isAdmin)   return { name: 'admin' }
    if (auth.isManager) return { name: 'manager' }
    if (auth.isWaiter)  return { name: 'waiter' }
    if (auth.isKitchen) return { name: 'kitchen' }
    if (auth.isBiller)  return { name: 'billing' }
  }
})

export default router