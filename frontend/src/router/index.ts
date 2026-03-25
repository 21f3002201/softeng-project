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
      path: '/customer',
      name: 'customer',
      component: () => import('../views/LandingPage.vue'),
    },
    {
      path: '/:pathMatch(.*)*',
      redirect: '/login',
    },
  ],
})

// ✅ Importing useAuthStore at the top is fine in ESM —
// it only imports the function definition, not the store instance.
// The instance is created here inside the guard, which runs during
// navigation — by then app.use(pinia) has already been called.
router.beforeEach((to) => {
  const auth = useAuthStore()

  if (to.meta.requiresAuth) {
    if (!auth.isLoggedIn) return { name: 'login' }

    // Role mismatch — redirect to the user's correct dashboard
    if (to.meta.role && to.meta.role !== auth.role) {
      return auth.isAdmin ? { name: 'admin' } : { name: 'manager' }
    }
  }

  // Already logged in — don't show login page again
  if (to.name === 'login' && auth.isLoggedIn) {
    return auth.isAdmin ? { name: 'admin' } : { name: 'manager' }
  }
})

export default router