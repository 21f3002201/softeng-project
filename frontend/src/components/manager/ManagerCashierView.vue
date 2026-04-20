<!-- Cashier billing view embedded inside ManagerDashboard -->
<template>
    <div class="grid grid-cols-1 xl:grid-cols-3 gap-6">
  
      <!-- Tables grid -->
      <div class="xl:col-span-2 bg-white rounded-2xl border border-gray-200">
        <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
          <h2 class="text-base font-semibold text-gray-900">Active Tables</h2>
          <button @click="loadTables" class="text-xs text-indigo-600 hover:text-indigo-800 font-medium flex items-center gap-1">
            🔄 Refresh
          </button>
        </div>
        <div v-if="tablesLoading" class="p-8 text-center text-gray-400">Loading…</div>
        <div v-else class="p-5">
          <div class="grid grid-cols-3 sm:grid-cols-4 gap-3">
            <button v-for="table in tables" :key="table.id" type="button"
              class="rounded-xl border-2 p-4 text-center transition"
              :class="tableTileClass(table)"
              @click="selectTable(table)">
              <div class="text-base font-bold"
                :class="table.status === 'BILL_REQUESTED' ? 'text-red-700' : table.status === 'OCCUPIED' ? 'text-green-700' : 'text-gray-400'">
                {{ table.id }}
              </div>
              <div class="text-xs mt-1 font-medium"
                :class="table.status === 'BILL_REQUESTED' ? 'text-red-600' : table.status === 'OCCUPIED' ? 'text-green-600' : 'text-gray-400'">
                {{ table.status === 'BILL_REQUESTED' ? 'Bill Due' : table.status === 'OCCUPIED' ? 'Occupied' : 'Empty' }}
              </div>
            </button>
          </div>
        </div>
      </div>
  
      <!-- Billing panel -->
      <div class="bg-white rounded-2xl border border-gray-200 flex flex-col">
        <div class="px-5 py-4 border-b border-gray-200">
          <h2 class="text-base font-semibold text-gray-900">Billing Details</h2>
        </div>
  
        <div v-if="!selectedTable" class="flex-1 flex flex-col items-center justify-center p-8 text-center text-gray-400">
          <p class="text-sm">Select an occupied table to view bill</p>
        </div>
  
        <div v-else-if="billLoading" class="flex-1 flex items-center justify-center p-8 text-gray-400">Loading bill…</div>
  
        <div v-else-if="!bill" class="flex-1 flex flex-col items-center justify-center p-8 text-center text-gray-400">
          <p class="text-sm">No active orders for {{ selectedTable.id }}</p>
          <button @click="selectedTable = null" class="mt-2 text-xs text-indigo-600">Deselect</button>
        </div>
  
        <div v-else class="flex-1 flex flex-col">
          <div class="px-5 py-4 border-b border-gray-100">
            <div class="flex items-center justify-between">
              <div>
                <h3 class="font-bold text-gray-900">Table {{ bill.table_no }}</h3>
                <p class="text-xs text-gray-500">#{{ bill.order_group_id?.slice(0,8).toUpperCase() }}</p>
              </div>
              <span class="px-3 py-1 rounded-full text-xs font-medium bg-indigo-50 text-indigo-700 border border-indigo-200">dine-in</span>
            </div>
          </div>
  
          <div class="px-5 py-4 space-y-3 flex-1">
            <div v-for="item in bill.items" :key="item.order_id"
              class="flex items-start justify-between gap-2 text-sm">
              <div class="flex items-start gap-2">
                <span class="text-xs font-bold text-gray-500 w-5">{{ item.quantity }}x</span>
                <span class="text-gray-800">{{ item.name }}</span>
              </div>
              <span class="font-medium text-gray-900 shrink-0">₹{{ item.amount.toFixed(2) }}</span>
            </div>
  
            <div class="pt-3 border-t border-gray-100 space-y-1 text-sm">
              <div class="flex justify-between text-gray-500"><span>Subtotal</span><span>₹{{ bill.subtotal.toFixed(2) }}</span></div>
              <div class="flex justify-between text-gray-500"><span>Tax ({{ (bill.tax_rate * 100).toFixed(0) }}%)</span><span>₹{{ bill.tax.toFixed(2) }}</span></div>
              <div class="flex justify-between font-bold text-gray-900 text-base"><span>Total</span><span>₹{{ bill.total.toFixed(2) }}</span></div>
            </div>
  
            <!-- Payment if not done -->
            <div v-if="!paymentDone" class="space-y-3 pt-2">
              <div class="grid grid-cols-3 gap-2">
                <button v-for="m in methods" :key="m.value" type="button"
                  class="flex flex-col items-center gap-1 p-2.5 rounded-xl border-2 text-xs font-medium transition"
                  :class="selectedPayment === m.value ? 'border-indigo-500 bg-indigo-50 text-indigo-700' : 'border-gray-200 text-gray-600 hover:border-gray-300'"
                  @click="selectedPayment = m.value">
                  <span class="text-lg">{{ m.icon }}</span>{{ m.label }}
                </button>
              </div>
              <button @click="processPayment" :disabled="!selectedPayment || paying"
                class="w-full py-2.5 rounded-xl bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700 disabled:opacity-50 transition">
                {{ paying ? 'Processing…' : `Pay ₹${bill.total.toFixed(2)}` }}
              </button>
            </div>
  
            <!-- Payment done -->
            <div v-else class="pt-2 text-center space-y-2">
              <div class="text-3xl">✅</div>
              <p class="text-sm font-semibold text-green-700">Payment Received!</p>
              <button @click="reset" class="w-full py-2 rounded-xl bg-gray-900 text-white text-sm font-medium hover:bg-gray-800 transition">Next Table</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </template>
  
  <script setup lang="ts">
  import { ref, onMounted } from 'vue'
  import { api } from '../../composables/useApi'
  
  const props = defineProps<{ restaurantId: string }>()
  
  type CashierTable = { id: string; seats: number; status: 'OCCUPIED' | 'EMPTY' | 'BILL_REQUESTED'; table_no: number }
  type BillItem     = { order_id: string; name: string; quantity: number; unit_price: number; amount: number }
  type Bill         = { table_no: number; order_group_id: string | null; items: BillItem[]; subtotal: number; tax_rate: number; tax: number; total: number }
  
  const tables        = ref<CashierTable[]>([])
  const tablesLoading = ref(false)
  const selectedTable = ref<CashierTable | null>(null)
  const bill          = ref<Bill | null>(null)
  const billLoading   = ref(false)
  const paymentDone   = ref(false)
  const selectedPayment = ref<string | null>(null)
  const paying        = ref(false)
  
  const methods = [
    { value: 'cash', label: 'Cash', icon: '💵' },
    { value: 'card', label: 'Card', icon: '💳' },
    { value: 'upi',  label: 'UPI',  icon: '📱' },
  ]
  
  async function loadTables() {
    if (!props.restaurantId) return
    tablesLoading.value = true
    try {
      const { data } = await api.get<CashierTable[]>(`/cashier/tables/${props.restaurantId}`)
      tables.value = Array.isArray(data) ? data : []
    } finally { tablesLoading.value = false }
  }
  
  async function selectTable(table: CashierTable) {
    selectedTable.value   = table
    bill.value            = null
    paymentDone.value     = false
    selectedPayment.value = null
    if (table.status === 'OCCUPIED' || table.status === 'BILL_REQUESTED') {
      billLoading.value = true
      try {
        const { data } = await api.get<Bill>(`/cashier/bill/${props.restaurantId}/${table.table_no}`)
        bill.value = data
      } catch { bill.value = null }
      finally { billLoading.value = false }
    }
  }
  
  async function processPayment() {
    if (!selectedTable.value || !selectedPayment.value) return
    paying.value = true
    try {
      await api.post('/cashier/payment', {
        table_no:       selectedTable.value.table_no,
        restaurant_id:  props.restaurantId,
        payment_method: selectedPayment.value,
      })
      paymentDone.value = true
      const t = tables.value.find((x) => x.id === selectedTable.value?.id)
      if (t) t.status = 'EMPTY'
    } finally { paying.value = false }
  }
  
  function reset() {
    selectedTable.value   = null
    bill.value            = null
    paymentDone.value     = false
    selectedPayment.value = null
    loadTables()
  }
  
  function tableTileClass(table: CashierTable) {
    const sel = selectedTable.value?.id === table.id
    if (table.status === 'BILL_REQUESTED') return sel ? 'border-red-400 ring-2 ring-red-100 bg-red-50' : 'border-red-300 bg-red-50/60 hover:border-red-400 animate-pulse'
    if (table.status === 'OCCUPIED')       return sel ? 'border-indigo-400 ring-2 ring-indigo-100 bg-indigo-50' : 'border-green-200 bg-green-50/60 hover:border-green-300'
    return sel ? 'border-gray-400 ring-2 ring-gray-100 bg-gray-50' : 'border-gray-200 hover:border-gray-300 opacity-60'
  }
  
  onMounted(loadTables)
  </script>