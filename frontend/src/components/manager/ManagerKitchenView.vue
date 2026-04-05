<!-- Kitchen display embedded inside ManagerDashboard — dark theme, no topbar -->
<template>
    <div class="bg-gray-950 rounded-2xl text-white overflow-hidden">
      <!-- Mini header -->
      <div class="flex items-center justify-between px-5 py-4 border-b border-gray-800">
        <div class="flex items-center gap-3">
          <span class="text-xl">🍳</span>
          <h2 class="text-base font-semibold">Kitchen Display</h2>
          <span class="px-2.5 py-0.5 rounded-full text-xs font-bold border"
            :class="orders.length > 0 ? 'bg-green-500/20 text-green-400 border-green-500 animate-pulse' : 'bg-gray-800 text-gray-400 border-gray-700'">
            {{ orders.length > 0 ? `${orders.length} ACTIVE` : 'ALL CLEAR' }}
          </span>
        </div>
        <div class="flex items-center gap-3">
          <span class="text-xs text-gray-400 font-mono">{{ currentTime }}</span>
          <button @click="loadOrders" class="text-xs text-indigo-400 hover:text-indigo-300">Refresh</button>
        </div>
      </div>
  
      <div class="p-5">
        <div v-if="loading" class="py-12 text-center text-gray-500">Loading orders…</div>
  
        <div v-else-if="orders.length === 0" class="py-16 text-center text-gray-600 space-y-2">
          <div class="text-5xl">✅</div>
          <p class="text-sm">No pending orders.</p>
        </div>
  
        <div v-else class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          <div v-for="group in orders" :key="group.order_group_id"
            class="rounded-2xl border bg-gray-900 overflow-hidden"
            :class="groupCardClass(group.status)">
            <div class="flex items-start justify-between px-4 py-3 border-b border-gray-800">
              <div>
                <div class="flex items-center gap-2">
                  <span class="text-sm font-bold">#-{{ group.order_group_id.slice(0,6).toUpperCase() }}</span>
                  <span class="px-2 py-0.5 rounded-full text-xs font-semibold"
                    :class="statusBadgeClass(group.status)">{{ capitalize(group.status) }}</span>
                </div>
                <div class="text-xs text-gray-400 mt-0.5">
                  {{ group.table_no ? `Table ${group.table_no}` : 'Takeaway' }} · {{ timeAgo(group.created_at) }}
                </div>
              </div>
              <div v-if="isUrgent(group.created_at)"
                class="w-7 h-7 rounded-full bg-red-500 flex items-center justify-center text-white text-xs font-bold animate-bounce">!</div>
            </div>
            <div class="px-4 py-3 space-y-2">
              <div v-for="item in group.items" :key="item.order_id"
                class="flex items-center gap-2 text-sm"
                :class="item.status === 'ready' ? 'opacity-40 line-through' : ''">
                <span class="inline-flex items-center justify-center w-8 h-5 rounded bg-gray-700 text-gray-200 text-xs font-bold">{{ item.quantity }}x</span>
                <span class="text-gray-100">{{ item.name }}</span>
              </div>
            </div>
            <div class="px-4 pb-4">
              <button v-if="group.status === 'pending'" @click="markGroup(group.order_group_id, 'preparing')"
                class="w-full py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-sm font-semibold transition">
                Start Cooking
              </button>
              <button v-else-if="group.status === 'preparing'" @click="markGroup(group.order_group_id, 'ready')"
                class="w-full py-2.5 rounded-xl bg-green-600 hover:bg-green-700 text-white text-sm font-semibold transition">
                Mark Ready
              </button>
              <div v-else class="w-full py-2.5 rounded-xl border border-gray-700 text-gray-500 text-sm font-semibold text-center">
                ✓ Served — Awaiting Pickup
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </template>
  
  <script setup lang="ts">
  import { ref, onMounted, onUnmounted } from 'vue'
  import { api } from '../../composables/useApi'
  
  const props = defineProps<{ restaurantId: string }>()
  
  type OrderItem  = { order_id: string; name: string; quantity: number; status: string }
  type OrderGroup = { order_group_id: string; table_no: number | null; created_at: string; status: string; items: OrderItem[] }
  
  const orders      = ref<OrderGroup[]>([])
  const loading     = ref(true)
  const currentTime = ref('')
  
  let clockTimer:   ReturnType<typeof setInterval>
  let refreshTimer: ReturnType<typeof setInterval>
  
  async function loadOrders() {
    if (!props.restaurantId) return
    try {
      const { data } = await api.get<OrderGroup[]>(`/kitchen/orders/${props.restaurantId}`)
      orders.value = data
    } finally { loading.value = false }
  }
  
  async function markGroup(groupId: string, newStatus: string) {
    await api.patch(`/kitchen/orders/group/${groupId}/status`, { status: newStatus })
    await loadOrders()
  }
  
  function capitalize(s: string) { return s.charAt(0).toUpperCase() + s.slice(1) }
  function timeAgo(d: string) {
    const diff = Math.floor((Date.now() - new Date(d).getTime()) / 60000)
    return diff < 1 ? 'just now' : `${diff}m ago`
  }
  function isUrgent(d: string) { return Math.floor((Date.now() - new Date(d).getTime()) / 60000) > 15 }
  function groupCardClass(s: string) {
    if (s === 'pending')   return 'border-yellow-500/40'
    if (s === 'preparing') return 'border-blue-500/40'
    if (s === 'ready')     return 'border-green-500/40'
    return 'border-gray-700'
  }
  function statusBadgeClass(s: string) {
    if (s === 'pending')   return 'bg-yellow-500/20 text-yellow-400'
    if (s === 'preparing') return 'bg-blue-500/20 text-blue-400'
    if (s === 'ready')     return 'bg-green-500/20 text-green-400'
    return 'bg-gray-700 text-gray-400'
  }
  
  onMounted(() => {
    loadOrders()
    clockTimer   = setInterval(() => { currentTime.value = new Date().toLocaleTimeString() }, 1000)
    refreshTimer = setInterval(loadOrders, 15000)
  })
  onUnmounted(() => { clearInterval(clockTimer); clearInterval(refreshTimer) })
  </script>