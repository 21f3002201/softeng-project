<template>
  <div class="min-h-screen bg-gradient-to-br from-orange-50 via-white to-red-50">
    <!-- Header -->
    <div class="bg-white border-b border-gray-200 shadow-sm">
      <div class="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 bg-orange-600 rounded-lg flex items-center justify-center">
            <span class="text-white font-bold text-lg">🍳</span>
          </div>
          <div>
            <h1 class="text-2xl font-bold text-gray-900">Kitchen Display System</h1>
            <p class="text-sm text-gray-500">{{ currentTime }}</p>
            <p class="text-xs font-medium text-orange-700 mt-1">Restaurant: {{ restaurantName }}</p>
          </div>
        </div>
        <button
          @click="handleLogout"
          class="px-4 py-2 rounded-lg bg-red-600 text-white font-medium hover:bg-red-700 transition"
        >
          Logout
        </button>
      </div>
    </div>

    <!-- Main Content -->
    <main class="max-w-7xl mx-auto px-6 py-8">
      <!-- Stats -->
      <div class="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
        <div class="bg-white rounded-lg border border-gray-200 p-4 shadow-sm">
          <div class="text-sm text-gray-500 font-medium">Total Orders</div>
          <div class="text-3xl font-bold text-orange-600 mt-1">{{ orders.length }}</div>
        </div>
        <div class="bg-white rounded-lg border border-gray-200 p-4 shadow-sm">
          <div class="text-sm text-gray-500 font-medium">Pending</div>
          <div class="text-3xl font-bold text-blue-600 mt-1">{{ ordersByStatus('pending').length }}</div>
        </div>
        <div class="bg-white rounded-lg border border-gray-200 p-4 shadow-sm">
          <div class="text-sm text-gray-500 font-medium">Ready to Serve</div>
          <div class="text-3xl font-bold text-green-600 mt-1">{{ ordersByStatus('ready').length }}</div>
        </div>
        <div class="bg-white rounded-lg border border-gray-200 p-4 shadow-sm">
          <div class="text-sm text-gray-500 font-medium">Served</div>
          <div class="text-3xl font-bold text-purple-600 mt-1">{{ ordersByStatus('served').length }}</div>
        </div>
      </div>

      <!-- Filter and Refresh -->
      <div class="flex gap-2 mb-6">
        <button @click="loadOrders" class="px-4 py-2 rounded-lg bg-gray-200 text-gray-900 font-medium hover:bg-gray-300">
          Refresh
        </button>
        <select v-model="statusFilter" @change="loadOrders" class="px-4 py-2 rounded-lg border border-gray-300 bg-white">
          <option value="">All Orders</option>
          <option value="pending">Pending</option>
          <option value="served">Served</option>
          <option value="ready">Ready</option>
        </select>
      </div>

      <!-- Orders Grid -->
      <div class="bg-white rounded-lg border border-gray-200 shadow-sm p-6">
        <h2 class="text-lg font-semibold text-gray-900 mb-4">Active Orders</h2>
        <div v-if="loading" class="text-center py-8 text-gray-500">Loading orders...</div>
        <div v-else-if="filteredOrders.length === 0" class="text-center py-8 text-gray-500">
          <p>No orders to display</p>
        </div>
        <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div
            v-for="order in filteredOrders"
            :key="order.id"
            class="border-2 border-gray-300 rounded-lg p-4 hover:shadow-md transition"
          >
            <div class="flex justify-between items-start mb-3">
              <div>
                <p class="text-sm text-gray-600">Table</p>
                <p class="text-2xl font-bold text-gray-900">{{ order.table_no }}</p>
              </div>
              <span :class="[
                'px-2 py-1 rounded text-xs font-bold',
                order.status === 'pending' ? 'bg-yellow-100 text-yellow-800' :
                order.status === 'served' ? 'bg-purple-100 text-purple-800' :
                'bg-green-100 text-green-800'
              ]">
                {{ order.status.toUpperCase() }}
              </span>
            </div>
            <p class="text-sm text-gray-600 mb-2">Amount: ₹{{ order.total_amount.toFixed(2) }}</p>
            <p class="text-xs text-gray-500 mb-3">{{ formatTime(order.created_at) }}</p>
            <button
              v-if="order.status !== 'served'"
              @click="completeOrder(order.id)"
              class="w-full px-3 py-2 rounded-lg bg-green-600 text-white font-medium hover:bg-green-700 transition text-sm"
            >
              Mark Complete
            </button>
            <button
              v-else
              disabled
              class="w-full px-3 py-2 rounded-lg bg-gray-400 text-white font-medium text-sm opacity-60"
            >
              Completed
            </button>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '../../stores/auth'
import { api } from '../../composables/useApi'

type KitchenOrder = {
  id: string
  restaurant_id: string
  table_no: number
  status: string
  total_amount: number
  created_at?: string | null
  served_at?: string | null
}

type KitchenOrdersResponse = {
  orders: KitchenOrder[]
  count: number
}

const auth = useAuthStore()
const orders = ref<KitchenOrder[]>([])
const loading = ref(false)
const currentTime = ref('')
const statusFilter = ref('')
const restaurantId = localStorage.getItem('restaurant_id')
const restaurantName = ref(localStorage.getItem('restaurant_name') ?? restaurantId ?? 'Current restaurant')

const filteredOrders = computed(() => {
  if (!statusFilter.value) return orders.value
  return orders.value.filter((o) => o.status === statusFilter.value)
})

function ordersByStatus(status: string) {
  return orders.value.filter((o) => o.status === status)
}

function formatTime(dateStr: string | null | undefined) {
  if (!dateStr) return 'N/A'
  try {
    return new Date(dateStr).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })
  } catch {
    return 'N/A'
  }
}

async function loadOrders() {
  loading.value = true
  try {
    const { data } = await api.get<KitchenOrdersResponse>('/kitchen/orders', {
      params: {
        restaurant_id: restaurantId ?? undefined,
        status: statusFilter.value || undefined,
      },
    })
    const result = data
    orders.value = result.orders
  } catch (err) {
    console.error('Failed to load orders:', err)
  } finally {
    loading.value = false
  }
}

async function completeOrder(orderId: string) {
  try {
    await api.post(`/kitchen/orders/${orderId}/complete`)
    await loadOrders()
  } catch (err) {
    console.error('Failed to complete order:', err)
  }
}

const handleLogout = async () => {
  await auth.logout()
}

onMounted(() => {
  loadOrders()
  restaurantName.value = localStorage.getItem('restaurant_name') ?? restaurantId ?? 'Current restaurant'
  // Update current time
  const updateTime = () => {
    const now = new Date()
    currentTime.value = now.toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit'
    })
  }
  updateTime()
  setInterval(updateTime, 1000)
})
</script>
