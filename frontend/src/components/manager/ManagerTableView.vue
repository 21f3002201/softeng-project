<!-- Reuses waiter table grid + order placement, embedded inside ManagerDashboard -->
<template>
    <div class="space-y-4">
      <div class="flex items-center justify-between flex-wrap gap-3">
        <div>
          <h2 class="text-xl font-bold text-gray-900">Tables & Orders</h2>
          <p class="text-sm text-gray-500">Select a table to view or place orders.</p>
        </div>
        <div class="flex items-center gap-4 text-sm text-gray-600">
          <span class="flex items-center gap-1.5"><span class="w-3 h-3 rounded-full border-2 border-gray-300 bg-white inline-block"></span>Available</span>
          <span class="flex items-center gap-1.5"><span class="w-3 h-3 rounded-full bg-green-400 inline-block"></span>Occupied</span>
          <span class="flex items-center gap-1.5"><span class="w-3 h-3 rounded-full bg-red-300 inline-block"></span>Bill Req</span>
          <button @click="loadTables" class="text-xs text-indigo-600 hover:text-indigo-800 font-medium">Refresh</button>
        </div>
      </div>
  
      <div v-if="tablesLoading" class="py-10 text-center text-gray-400">Loading tables…</div>
      <div v-else class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
        <button v-for="table in tables" :key="table.id" type="button"
          class="rounded-2xl border-2 bg-white p-5 text-left transition min-h-[140px] flex flex-col justify-between shadow-sm hover:shadow-md"
          :class="tableCardClass(table)"
          @click="selectTable(table)">
          <div class="flex items-start justify-between">
            <span class="text-xl font-bold text-gray-800">{{ table.id }}</span>
            <span class="text-xs text-gray-400">{{ table.seats }} seats</span>
          </div>
          <span class="text-xs font-semibold tracking-widest uppercase mt-auto"
            :class="tableStatusTextClass(table.status)">
            {{ table.status === 'EMPTY' ? 'Empty' : table.status === 'OCCUPIED' ? 'Occupied' : 'Bill Req' }}
          </span>
        </button>
      </div>
  
      <!-- Selected table orders panel -->
      <div v-if="selectedTable" class="bg-white rounded-2xl border border-gray-200">
        <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
          <h3 class="text-base font-semibold text-gray-900">{{ selectedTable.id }} — Active Orders</h3>
          <button @click="selectedTable = null" class="text-xs text-gray-400 hover:text-gray-600">Deselect</button>
        </div>
        <div v-if="activeOrders.length === 0" class="p-6 text-center text-gray-400 text-sm">No active orders for this table.</div>
        <div v-else class="overflow-x-auto">
          <table class="min-w-full text-sm">
            <thead class="bg-gray-50 text-gray-600">
              <tr>
                <th class="text-left font-medium px-5 py-3">Item</th>
                <th class="text-center font-medium px-5 py-3">Qty</th>
                <th class="text-right font-medium px-5 py-3">Amount</th>
                <th class="text-left font-medium px-5 py-3">Status</th>
                <th class="text-left font-medium px-5 py-3">Phone</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="order in activeOrders" :key="order.id" class="border-t border-gray-100">
                <td class="px-5 py-3 font-medium text-gray-900">{{ order.menu_name }}</td>
                <td class="px-5 py-3 text-center text-gray-600">{{ order.quantity }}</td>
                <td class="px-5 py-3 text-right font-medium text-gray-900">₹{{ (order.price * order.quantity).toFixed(2) }}</td>
                <td class="px-5 py-3">
                  <span class="inline-flex px-2.5 py-1 rounded-full text-xs font-medium"
                    :class="statusClass(order.status)">{{ order.status }}</span>
                </td>
                <td class="px-5 py-3 text-gray-500">{{ order.customer_ph_no }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </template>
  
  <script setup lang="ts">
  import { ref, onMounted } from 'vue'
  import { api } from '../../composables/useApi'
  
  const props = defineProps<{ restaurantId: string }>()
  
  type WaiterTable = { id: string; seats: number; status: 'EMPTY' | 'OCCUPIED' | 'BILL_REQUESTED' }
  type ActiveOrder = { id: string; menu_name: string; price: number; quantity: number; status: string; customer_ph_no: string }
  
  const tables        = ref<WaiterTable[]>([])
  const tablesLoading = ref(false)
  const selectedTable = ref<WaiterTable | null>(null)
  const activeOrders  = ref<ActiveOrder[]>([])
  
  async function loadTables() {
    if (!props.restaurantId) return
    tablesLoading.value = true
    try {
      const { data } = await api.get<WaiterTable[]>(`/waiter/tables/${props.restaurantId}`)
      tables.value = Array.isArray(data) ? data : []
    } finally { tablesLoading.value = false }
  }
  
  async function selectTable(table: WaiterTable) {
    selectedTable.value = table
    const tableNo = parseInt(table.id.replace(/\D/g, ''), 10)
    try {
      const { data } = await api.get<ActiveOrder[]>(`/waiter/orders/${props.restaurantId}?table_no=${tableNo}`)
      activeOrders.value = data
    } catch { activeOrders.value = [] }
  }
  
  function tableCardClass(t: WaiterTable) {
    if (t.status === 'OCCUPIED')       return 'border-green-300 bg-green-50/40'
    if (t.status === 'BILL_REQUESTED') return 'border-red-200 bg-red-50/40'
    return 'border-gray-200 hover:border-indigo-200'
  }
  function tableStatusTextClass(s: string) {
    if (s === 'OCCUPIED')       return 'text-green-600'
    if (s === 'BILL_REQUESTED') return 'text-red-500'
    return 'text-gray-400'
  }
  function statusClass(s: string) {
    const map: Record<string, string> = {
      pending:   'bg-yellow-50 text-yellow-700 border border-yellow-200',
      preparing: 'bg-blue-50 text-blue-700 border border-blue-200',
      ready:     'bg-green-50 text-green-700 border border-green-200',
      completed: 'bg-indigo-50 text-indigo-600 border border-indigo-200',
      done:      'bg-gray-100 text-gray-500 border border-gray-200',
    }
    return map[s] ?? 'bg-gray-100 text-gray-500'
  }
  
  onMounted(loadTables)
  </script>