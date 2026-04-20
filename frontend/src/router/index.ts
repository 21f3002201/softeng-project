import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const ROLE_ROUTES: Record<string, string> = {
  admin:         'admin',
  manager:       'manager',
  wait_staff:    'waiter',
  kitchen_staff: 'kitchen',
  cashier:       'cashier',
}

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {path: '/',          name: 'home',    component: () => import('../views/Home.vue') },
    { path: '/customer/login',       name: 'user',       component: () => import('../views/customer/LandingPage.vue') },
    { path: '/login',   name: 'login',   component: () => import('../views/Login.vue') },
    { path: '/admin',   name: 'admin',   component: () => import('../views/admin/AdminDashboard.vue'),     meta: { requiresAuth: true, role: 'admin' }         },
    { path: '/manager', name: 'manager', component: () => import('../views/manager/ManagerDashboard.vue'), meta: { requiresAuth: true, role: 'manager' }       },
    { path: '/waiter',  name: 'waiter',  component: () => import('../views/waiter/WaiterDashboard.vue'),   meta: { requiresAuth: true, role: 'wait_staff' }    },
    { path: '/kitchen', name: 'kitchen', component: () => import('../views/kitchen/KitchenDashboard.vue'), meta: { requiresAuth: true, role: 'kitchen_staff' } },
    { path: '/cashier', name: 'cashier', component: () => import('../views/cashier/CashierDashboard.vue'), meta: { requiresAuth: true, role: 'cashier' }       },
    { path: '/customer/order', name: 'customer-order', component: () => import('../views/customer/CustomerOrder.vue') },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

router.beforeEach((to) => {
  const auth = useAuthStore()

  if (to.meta.requiresAuth) {
    if (!auth.isLoggedIn) return { name: 'login' }
    if (to.meta.role && to.meta.role !== auth.role) {
      const correctRoute = ROLE_ROUTES[auth.role ?? '']
      return correctRoute ? { name: correctRoute } : { name: 'login' }
    }
  }

  if (to.name === 'login' && auth.isLoggedIn) {
    const correctRoute = ROLE_ROUTES[auth.role ?? '']
    return correctRoute ? { name: correctRoute } : undefined
  }
})

export default router