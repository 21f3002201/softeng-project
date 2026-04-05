import { createRouter, createWebHistory } from 'vue-router'
import LandingPage from '../views/LandingPage.vue'
import AdminDashboard from '../views/admin/AdminDashboard.vue'
import ManagerDashboard from '../views/manager/ManagerDashboard.vue'
import Login from '../views/Login.vue'
import CustomerQRScan from "../views/customer/CustomerQRScan.vue"
import OrderTypeSelect from "../views/customer/OrderTypeSelect.vue"
import CustomerMenu from "../views/customer/CustomerMenu.vue"
import CartSummary from "../views/customer/CartSummary.vue"
import OrderSuccess from "../components/customer/OrderSuccess.vue"
import MyOrders from '../views/customer/MyOrders.vue'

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
    component: AdminDashboard
  },
  {
    path: '/manager',
    name: 'Manager',
    component: ManagerDashboard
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
  },

  {
  path: '/customer/my-orders',
  component: MyOrders
}

]


const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router