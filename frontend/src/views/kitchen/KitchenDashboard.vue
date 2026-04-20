<template>
  <div class="min-h-screen bg-gray-950 text-white">
    <!-- Topbar -->
    <header class="flex items-center justify-between px-6 py-4 border-b border-gray-800">
      <div class="flex items-center gap-4">
        <button @click="auth.logout()" class="text-gray-400 hover:text-white transition">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
          </svg>
        </button>
        <span class="text-2xl">🍳</span>
        <h1 class="text-lg font-bold tracking-tight">Kitchen Display System</h1>
      </div>

      <div class="flex items-center gap-4">
        <span class="px-3 py-1 rounded-full text-xs font-bold border"
          :class="hasNewOrders ? 'bg-green-500/20 text-green-400 border-green-500 animate-pulse' : 'bg-gray-800 text-gray-400 border-gray-700'">
          {{ hasNewOrders ? 'LIVE ORDERS' : 'NO ORDERS' }}
        </span>
        <span class="text-sm text-gray-400 font-mono">{{ currentTime }}</span>
      </div>
    </header>

    <main class="px-6 py-6">
      <!-- Loading -->
      <div v-if="loading" class="flex items-center justify-center py-20 text-gray-500">
        Loading orders…
      </div>

      <!-- No orders -->
      <div v-else-if="orders.length === 0"
        class="flex flex-col items-center justify-center py-24 text-gray-600 space-y-3">
        <span class="text-6xl">✅</span>
        <p class="text-lg font-medium">All caught up! No pending orders.</p>
      </div>

      <!-- Order cards grid -->
      <div v-else class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">
        <div
          v-for="group in orders" :key="group.order_group_id"
          class="rounded-2xl border bg-gray-900 overflow-hidden transition"
          :class="groupCardClass(group.status)"
        >
          <!-- Card header -->
          <div class="flex items-start justify-between px-5 py-4 border-b border-gray-800">
            <div>
              <div class="flex items-center gap-3">
                <span class="text-lg font-bold text-white">#-{{ shortId(group.order_group_id) }}</span>
                <span class="px-2.5 py-0.5 rounded-full text-xs font-semibold"
                  :class="statusBadgeClass(group.status)">
                  {{ capitalize(group.status) }}
                </span>
              </div>
              <div class="mt-1 flex items-center gap-3 text-sm text-gray-400">
                <span>Table {{ group.table_no }}</span>
                <span>•</span>
                <span class="flex items-center gap-1">
                  <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                    <circle cx="12" cy="12" r="10"/><path stroke-linecap="round" stroke-linejoin="round" d="M12 6v6l4 2"/>
                  </svg>
                  {{ timeAgo(group.created_at) }}
                </span>
              </div>
            </div>
            <!-- Urgency indicator -->
            <div v-if="isUrgent(group.created_at)"
              class="w-8 h-8 rounded-full bg-red-500 flex items-center justify-center text-white text-sm font-bold animate-bounce">
              !
            </div>
          </div>

          <!-- Items -->
          <div class="px-5 py-4 space-y-3">
            <div v-for="item in group.items" :key="item.order_id"
              class="flex items-start gap-3"
              :class="item.status === 'ready' ? 'opacity-50 line-through' : ''">
              <span class="inline-flex items-center justify-center w-9 h-6 rounded-md bg-gray-700 text-gray-200 text-xs font-bold shrink-0">
                {{ item.quantity }}x
              </span>
              <span class="text-sm text-gray-100">{{ item.name }}</span>
            </div>
          </div>

          <!-- Action button -->
          <div class="px-5 pb-5">
            <button
              v-if="group.status === 'pending'"
              @click="markGroupStatus(group.order_group_id, 'preparing')"
              class="w-full py-3 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-semibold text-sm transition flex items-center justify-center gap-2">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" d="M14.828 14.828a4 4 0 01-5.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
              </svg>
              Start Cooking
            </button>

            <button
              v-else-if="group.status === 'preparing'"
              @click="markGroupStatus(group.order_group_id, 'ready')"
              class="w-full py-3 rounded-xl bg-green-600 hover:bg-green-700 text-white font-semibold text-sm transition flex items-center justify-center gap-2">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
              </svg>
              Mark Ready
            </button>

            <!-- Served — static, no action -->
            <div v-else-if="group.status === 'ready'"
              class="w-full py-3 rounded-xl border border-gray-700 text-gray-500 font-semibold text-sm flex items-center justify-center gap-2">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7"/>
              </svg>
              Served — Awaiting Pickup
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { api } from '../../composables/useApi'
import { useAuthStore } from '../../stores/auth'

const auth         = useAuthStore()
const restaurantId = localStorage.getItem('restaurant_id') ?? ''

type OrderItem = { order_id: string; name: string; price: number; quantity: number; status: string }
type OrderGroup = {
  order_group_id: string; table_no: number; created_at: string
  status: string; items: OrderItem[]
}

const orders  = ref<OrderGroup[]>([])
const loading = ref(true)

const hasNewOrders = computed(() => orders.value.length > 0)

// Live clock
const currentTime = ref('')
let clockTimer: ReturnType<typeof setInterval>
function updateClock() {
  currentTime.value = new Date().toLocaleTimeString('en-US', {
    hour: '2-digit', minute: '2-digit', second: '2-digit'
  })
}

// Auto-refresh every 15 seconds
let refreshTimer: ReturnType<typeof setInterval>

async function loadOrders() {
  if (!restaurantId) return
  try {
    const { data } = await api.get<OrderGroup[]>(`/kitchen/orders/${restaurantId}`)
    orders.value = data
  } catch {
    //
  } finally {
    loading.value = false
  }
}

async function markGroupStatus(groupId: string, newStatus: string) {
  try {
    await api.patch(`/kitchen/orders/group/${groupId}/status`, { status: newStatus })
    await loadOrders()
  } catch {
    //
  }
}

// Helpers
function shortId(id: string) {
  return id.slice(0, 6).toUpperCase()
}

function capitalize(s: string) {
  return s.charAt(0).toUpperCase() + s.slice(1)
}

function timeAgo(dateStr: string): string {
  const diff = Math.floor((Date.now() - new Date(dateStr).getTime()) / 60000)
  if (diff < 1)  return 'just now'
  if (diff === 1) return '1 minute ago'
  return `${diff} minutes ago`
}

function isUrgent(dateStr: string): boolean {
  const diff = Math.floor((Date.now() - new Date(dateStr).getTime()) / 60000)
  return diff > 15
}

function groupCardClass(status: string) {
  if (status === 'pending')   return 'border-yellow-500/40'
  if (status === 'preparing') return 'border-blue-500/40'
  if (status === 'ready')     return 'border-green-500/40'
  return 'border-gray-700'
}

function statusBadgeClass(status: string) {
  if (status === 'pending')   return 'bg-yellow-500/20 text-yellow-400'
  if (status === 'preparing') return 'bg-blue-500/20 text-blue-400'
  if (status === 'ready')     return 'bg-green-500/20 text-green-400'
  return 'bg-gray-700 text-gray-400'
}

onMounted(() => {
  loadOrders()
  updateClock()
  clockTimer   = setInterval(updateClock, 1000)
  refreshTimer = setInterval(loadOrders, 15000)  // poll every 15s
})

onUnmounted(() => {
  clearInterval(clockTimer)
  clearInterval(refreshTimer)
})
</script>