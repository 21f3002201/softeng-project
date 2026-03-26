import { createRouter, createWebHistory } from 'vue-router'
import LandingPage from '../views/LandingPage.vue'
import AdminDashboard from '../views/admin/AdminDashboard.vue'
import ManagerDashboard from '../views/manager/ManagerDashboard.vue'
import KitchenDisplay from '../views/kitchen/KitchenDisplay.vue'
import BillingSystem from '../views/billing/BillingSystem.vue'
import Login from '../views/Login.vue'
import CustomerQRScan from "../views/customer/CustomerQRScan.vue"
import OrderTypeSelect from "../views/customer/OrderTypeSelect.vue"
import CustomerMenu from "../views/customer/CustomerMenu.vue"
import CartSummary from "../views/customer/CartSummary.vue"
import OrderSuccess from "../components/customer/OrderSuccess.vue"
import { getStoredRole, hasRequiredRole, restoreSession, type UserRole } from '../services/auth'

// Role-based route guard
function requireRole(roles: UserRole[]) {
  return async (_to: unknown, _from: unknown, next: (path?: string) => void) => {
    if (!getStoredRole()) {
      await restoreSession()
    }

    if (hasRequiredRole(roles)) {
      next()
    } else {
      next('/login')
    }
  }
}

const routes = [
  {
    path: '/',
    name: 'Landing',
    component: LandingPage
  },
  {
    path: '/login',
    name: 'Login',
    component: Login
  },
  {
    path: '/admin',
    name: 'Admin',
    component: AdminDashboard,
    beforeEnter: requireRole(['admin'])
  },
  {
    path: '/manager',
    name: 'Manager',
    component: ManagerDashboard,
    beforeEnter: requireRole(['manager'])
  },
  {
    path: '/kitchen',
    name: 'Kitchen',
    component: KitchenDisplay,
    beforeEnter: requireRole(['kitchen_staff'])
  },
  {
    path: '/billing',
    name: 'Billing',
    component: BillingSystem,
    beforeEnter: requireRole(['biller'])
  },
  {
    path: "/customer/scan",
    component: CustomerQRScan
  },
  {
    path: "/customer/order-type",
    component: OrderTypeSelect
  },
  {
    path: "/customer/menu",
    component: CustomerMenu
  },
  {
    path: "/customer/cart",
    component: CartSummary
  },
  {
    path: "/customer/order-success",
    component: OrderSuccess
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router