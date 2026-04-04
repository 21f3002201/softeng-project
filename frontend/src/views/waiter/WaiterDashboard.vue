<template>
  <div class="min-h-screen bg-gray-50 text-gray-800">
    <AdminTopbar title="Waiter Dashboard" :subtitle="`${storeName} · Table Management`" />

    <main class="px-6 py-6 max-w-7xl mx-auto space-y-6">

      <!-- ── TABLE MANAGEMENT ─────────────────────────────── -->
      <section v-if="activeView === 'tables'" class="space-y-4">
        <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
          <div>
            <h2 class="text-2xl font-bold text-gray-900">Table Management</h2>
            <p class="text-sm text-gray-500">Select a table to take orders or update status.</p>
          </div>
          <!-- Legend -->
          <div class="flex items-center gap-4 text-sm text-gray-600">
            <span class="flex items-center gap-1.5">
              <span class="w-3 h-3 rounded-full border-2 border-gray-300 bg-white inline-block"></span> Available
            </span>
            <span class="flex items-center gap-1.5">
              <span class="w-3 h-3 rounded-full bg-green-400 inline-block"></span> Occupied
            </span>
            <span class="flex items-center gap-1.5">
              <span class="w-3 h-3 rounded-full bg-red-300 inline-block"></span> Bill Req
            </span>
          </div>
        </div>

        <!-- Table grid -->
        <div v-if="tablesLoading" class="py-20 text-center text-gray-400">Loading tables…</div>
        <div v-else class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
          <button
            v-for="table in tables"
            :key="table.id"
            type="button"
            class="rounded-2xl border-2 bg-white p-4 text-left transition min-h-[160px] flex flex-col justify-between shadow-sm hover:shadow-md"
            :class="tableCardClass(table)"
            @click="selectTable(table)"
          >
            <div class="flex items-start justify-between">
              <span class="text-xl font-bold text-gray-800">{{ table.id }}</span>
              <span class="flex items-center gap-1 text-xs text-gray-500">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="1.5" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round"
                    d="M15 19.128a9.38 9.38 0 002.625.372 9.337 9.337 0 004.121-.952 4.125 4.125 0 00-7.533-2.493M15 19.128v-.003c0-1.113-.285-2.16-.786-3.07M15 19.128v.106A12.318 12.318 0 018.624 21c-2.331 0-4.512-.645-6.374-1.766l-.001-.109a6.375 6.375 0 0111.964-3.07M12 6.375a3.375 3.375 0 11-6.75 0 3.375 3.375 0 016.75 0zm8.25 2.25a2.625 2.625 0 11-5.25 0 2.625 2.625 0 015.25 0z" />
                </svg>
                {{ table.seats }}
              </span>
            </div>

            <div class="mt-auto">
              <span class="text-xs font-semibold tracking-widest uppercase"
                :class="tableStatusTextClass(table.status)">
                {{ table.status }}
              </span>
            </div>
          </button>
        </div>
      </section>

      <!-- ── ORDER VIEW ───────────────────────────────────── -->
      <section v-else-if="activeView === 'order'" class="space-y-6">
        <!-- Header -->
        <div class="flex items-center justify-between">
          <div>
            <button @click="activeView = 'tables'"
              class="flex items-center gap-2 text-sm text-indigo-600 hover:text-indigo-800 font-medium mb-2">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
              </svg>
              Back to Tables
            </button>
            <h2 class="text-2xl font-bold text-gray-900">{{ selectedTable?.id }} — Take Order</h2>
            <p class="text-sm text-gray-500">{{ selectedTable?.seats }} seats · {{ selectedTable?.status }}</p>
          </div>
          <button
            v-if="cart.length > 0"
            @click="submitOrder"
            :disabled="orderSubmitting"
            class="px-5 py-2.5 rounded-xl bg-indigo-600 text-white font-medium hover:bg-indigo-700 disabled:opacity-60 transition flex items-center gap-2"
          >
            <svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            {{ orderSubmitting ? 'Placing…' : `Place Order (${cartCount})` }}
          </button>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <!-- Menu items -->
          <div class="lg:col-span-2 space-y-4">
            <div class="flex items-center gap-3">
              <input v-model="menuSearch" type="search" placeholder="Search menu…"
                class="flex-1 px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200" />
            </div>

            <div v-if="menuLoading" class="py-10 text-center text-gray-400">Loading menu…</div>
            <div v-else class="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <button
                v-for="item in filteredMenu"
                :key="item.id"
                type="button"
                class="flex items-center gap-3 bg-white rounded-xl border border-gray-200 p-3 text-left hover:border-indigo-300 hover:shadow-sm transition"
                @click="addToCart(item)"
              >
                <div class="w-14 h-14 rounded-lg bg-gray-100 overflow-hidden shrink-0 flex items-center justify-center">
                  <img v-if="item.image_base64"
                    :src="item.image_base64.startsWith('data:') ? item.image_base64 : `data:image/jpeg;base64,${item.image_base64}`"
                    class="w-full h-full object-cover" alt="" />
                  <span v-else class="text-xl">🍽️</span>
                </div>
                <div class="flex-1 min-w-0">
                  <div class="text-sm font-semibold text-gray-900 truncate">{{ item.name }}</div>
                  <div v-if="item.description" class="text-xs text-gray-500 truncate">{{ item.description }}</div>
                  <div class="text-sm font-bold text-indigo-600 mt-1">₹{{ item.price.toFixed(2) }}</div>
                </div>
                <div class="shrink-0">
                  <span class="inline-flex items-center justify-center w-7 h-7 rounded-full bg-indigo-50 text-indigo-700 text-lg font-bold">+</span>
                </div>
              </button>
              <div v-if="filteredMenu.length === 0" class="col-span-2 py-10 text-center text-gray-400">No items found</div>
            </div>
          </div>

          <!-- Cart -->
          <div class="bg-white rounded-2xl border border-gray-200 h-fit sticky top-24">
            <div class="px-5 py-4 border-b border-gray-200 flex items-center justify-between">
              <h3 class="text-base font-semibold text-gray-900">Current Order</h3>
              <span class="text-xs text-gray-500">{{ selectedTable?.id }}</span>
            </div>

            <div v-if="cart.length === 0" class="p-6 text-center text-gray-400 text-sm">
              Tap a menu item to add it
            </div>

            <div v-else class="p-4 space-y-3">
              <div v-for="(item, idx) in cart" :key="idx"
                class="flex items-center justify-between gap-3">
                <div class="flex-1 min-w-0">
                  <div class="text-sm font-medium text-gray-900 truncate">{{ item.name }}</div>
                  <div class="text-xs text-gray-500">₹{{ item.price.toFixed(2) }} each</div>
                </div>
                <div class="flex items-center gap-2 shrink-0">
                  <button @click="decreaseQty(idx)"
                    class="w-6 h-6 rounded-full border border-gray-300 text-gray-600 hover:bg-gray-100 text-sm font-bold flex items-center justify-center">−</button>
                  <span class="text-sm font-semibold w-4 text-center">{{ item.quantity }}</span>
                  <button @click="increaseQty(idx)"
                    class="w-6 h-6 rounded-full border border-gray-300 text-gray-600 hover:bg-gray-100 text-sm font-bold flex items-center justify-center">+</button>
                  <button @click="removeFromCart(idx)" class="text-red-400 hover:text-red-600 ml-1">
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12" />
                    </svg>
                  </button>
                </div>
              </div>

              <!-- Phone number -->
              <div class="pt-2">
                <label class="block text-xs font-medium text-gray-600 mb-1">Customer Phone *</label>
                <input v-model="customerPhone" type="tel"
                  class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                  placeholder="e.g. 9876543210" />
              </div>

              <div class="pt-2 border-t border-gray-100">
                <div class="flex items-center justify-between text-sm font-semibold text-gray-900">
                  <span>Total</span>
                  <span>₹{{ cartTotal.toFixed(2) }}</span>
                </div>
              </div>

              <p v-if="orderError" class="text-red-500 text-xs">{{ orderError }}</p>
            </div>
          </div>
        </div>

        <!-- Active orders for this table -->
        <div v-if="activeOrders.length > 0" class="bg-white rounded-2xl border border-gray-200">
          <div class="px-5 py-4 border-b border-gray-200">
            <h3 class="text-base font-semibold text-gray-900">Active Orders — {{ selectedTable?.id }}</h3>
          </div>
          <div class="overflow-x-auto">
            <table class="min-w-full text-sm">
              <thead class="bg-gray-50 text-gray-600">
                <tr>
                  <th class="text-left font-medium px-5 py-3">Item</th>
                  <th class="text-center font-medium px-5 py-3">Qty</th>
                  <th class="text-right font-medium px-5 py-3">Amount</th>
                  <th class="text-left font-medium px-5 py-3">Status</th>
                  <th class="text-right font-medium px-5 py-3">Action</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="order in activeOrders" :key="order.id" class="border-t border-gray-100">
                  <td class="px-5 py-3 font-medium text-gray-900">{{ order.menu_name }}</td>
                  <td class="px-5 py-3 text-center text-gray-600">{{ order.quantity }}</td>
                  <td class="px-5 py-3 text-right font-medium text-gray-900">₹{{ (order.price * order.quantity).toFixed(2) }}</td>
                  <td class="px-5 py-3">
                    <span class="inline-flex px-2.5 py-1 rounded-full text-xs font-medium"
                      :class="orderStatusClass(order.status)">
                      {{ order.status }}
                    </span>
                  </td>
                  <td class="px-5 py-3 text-right">
                    <button v-if="order.status === 'ready'"
                      @click="markCompleted(order.id)"
                      class="text-xs font-medium text-green-600 hover:text-green-800">
                      Mark Served
                    </button>
                    <button v-else-if="order.status === 'pending'"
                      @click="markCancelled(order.id)"
                      class="text-xs font-medium text-red-500 hover:text-red-700">
                      Cancel
                    </button>
                    <span v-else class="text-xs text-gray-400">—</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </section>

    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import AdminTopbar from '../../components/admin/AdminTopbar.vue'
import { api } from '../../composables/useApi'
import { useAuthStore } from '../../stores/auth'

const auth         = useAuthStore()
const restaurantId = localStorage.getItem('restaurant_id') ?? ''
const storeName    = computed(() => auth.name ?? 'Waiter')

// ── Types ─────────────────────────────────────────────────────────────────────
type TableStatus = 'EMPTY' | 'OCCUPIED' | 'BILL_REQUESTED'
type WaiterTable = { id: string; seats: number; status: TableStatus }
type MenuItem    = { id: string; name: string; description: string | null; price: number; image_base64: string }
type CartItem    = MenuItem & { quantity: number }
type ActiveOrder = {
  id: string; menu_id: string; menu_name: string; price: number
  quantity: number; table_no: number; status: string
  customer_ph_no: string; order_group_id: string | null; created_at: string
}

// ── View state ────────────────────────────────────────────────────────────────
const activeView   = ref<'tables' | 'order'>('tables')
const selectedTable = ref<WaiterTable | null>(null)

// ── Tables ────────────────────────────────────────────────────────────────────
const tables       = ref<WaiterTable[]>([])
const tablesLoading = ref(false)

async function loadTables() {
  if (!restaurantId) return
  tablesLoading.value = true
  try {
    const { data } = await api.get(`/waiter/tables/${restaurantId}`)
    // tables JSONB from DB: [{id, seats, status}] or generate defaults
    if (Array.isArray(data.tables) && data.tables.length > 0) {
      tables.value = data.tables
    } else {
      // Fallback: generate T1–T12 if no tables JSONB stored yet
      tables.value = Array.from({ length: 12 }, (_, i) => ({
        id:     `T${i + 1}`,
        seats:  [6, 4, 4, 2, 6, 4, 2, 4, 6, 2, 4, 4][i] ?? 4,
        status: 'EMPTY' as TableStatus,
      }))
    }
  } finally {
    tablesLoading.value = false
  }
}

function selectTable(table: WaiterTable) {
  selectedTable.value = table
  activeView.value    = 'order'
  loadMenu()
  loadActiveOrders()
}

function tableCardClass(table: WaiterTable): string {
  switch (table.status) {
    case 'OCCUPIED':       return 'border-green-300 bg-green-50/40'
    case 'BILL_REQUESTED': return 'border-red-200 bg-red-50/40'
    default:               return 'border-gray-200 hover:border-indigo-200'
  }
}

function tableStatusTextClass(status: TableStatus): string {
  switch (status) {
    case 'OCCUPIED':       return 'text-green-600'
    case 'BILL_REQUESTED': return 'text-red-500'
    default:               return 'text-gray-400'
  }
}

// ── Menu ──────────────────────────────────────────────────────────────────────
const menuItems   = ref<MenuItem[]>([])
const menuLoading = ref(false)
const menuSearch  = ref('')

const filteredMenu = computed(() => {
  const q = menuSearch.value.trim().toLowerCase()
  if (!q) return menuItems.value
  return menuItems.value.filter((i) => i.name.toLowerCase().includes(q))
})

async function loadMenu() {
  if (!restaurantId) return
  menuLoading.value = true
  try {
    const { data } = await api.get<MenuItem[]>(`/waiter/menu/${restaurantId}`)
    menuItems.value = data
  } finally {
    menuLoading.value = false
  }
}

// ── Cart ──────────────────────────────────────────────────────────────────────
const cart          = ref<CartItem[]>([])
const customerPhone = ref('')
const orderError    = ref('')
const orderSubmitting = ref(false)

const cartCount = computed(() => cart.value.reduce((s, i) => s + i.quantity, 0))
const cartTotal = computed(() => cart.value.reduce((s, i) => s + i.price * i.quantity, 0))

function addToCart(item: MenuItem) {
  const existing = cart.value.find((c) => c.id === item.id)
  if (existing) existing.quantity++
  else cart.value.push({ ...item, quantity: 1 })
}

function increaseQty(idx: number) {
  const row = cart.value[idx]
  if (!row) return
  row.quantity++
}
function decreaseQty(idx: number) {
  const row = cart.value[idx]
  if (!row) return
  if (row.quantity <= 1) removeFromCart(idx)
  else row.quantity--
}
function removeFromCart(idx: number) { cart.value.splice(idx, 1) }

async function submitOrder() {
  if (!customerPhone.value.trim()) {
    orderError.value = 'Please enter customer phone number.'
    return
  }
  if (!selectedTable.value) return

  orderError.value      = ''
  orderSubmitting.value = true

  try {
    await api.post('/waiter/orders', {
      restaurant_id:   restaurantId,
      table_no:        parseInt(selectedTable.value.id.replace('T', '')),
      customer_ph_no:  customerPhone.value.trim(),
      items: cart.value.map((c) => ({
        menu_id:       c.id,
        quantity:      c.quantity,
        table_no:      parseInt(selectedTable.value!.id.replace('T', '')),
        customer_ph_no: customerPhone.value.trim(),
      })),
    })

    cart.value          = []
    customerPhone.value = ''
    // Mark table occupied locally
    if (selectedTable.value) selectedTable.value.status = 'OCCUPIED'
    await loadActiveOrders()
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } } }
    orderError.value = err?.response?.data?.detail ?? 'Failed to place order.'
  } finally {
    orderSubmitting.value = false
  }
}

// ── Active orders ─────────────────────────────────────────────────────────────
const activeOrders = ref<ActiveOrder[]>([])

async function loadActiveOrders() {
  if (!restaurantId || !selectedTable.value) return
  const tableNo = parseInt(selectedTable.value.id.replace('T', ''))
  try {
    const { data } = await api.get<ActiveOrder[]>(
      `/waiter/orders/${restaurantId}?table_no=${tableNo}`
    )
    activeOrders.value = data
  } catch {
    activeOrders.value = []
  }
}

async function markCompleted(orderId: string) {
  await api.patch(`/waiter/orders/${orderId}/status`, { status: 'completed' })
  await loadActiveOrders()
}

async function markCancelled(orderId: string) {
  await api.patch(`/waiter/orders/${orderId}/status`, { status: 'cancelled' })
  await loadActiveOrders()
}

function orderStatusClass(status: string): string {
  switch (status) {
    case 'pending':   return 'bg-yellow-50 text-yellow-700 border border-yellow-200'
    case 'preparing': return 'bg-blue-50 text-blue-700 border border-blue-200'
    case 'ready':     return 'bg-green-50 text-green-700 border border-green-200'
    case 'completed': return 'bg-gray-50 text-gray-500 border border-gray-200'
    case 'cancelled': return 'bg-red-50 text-red-700 border border-red-200'
    default:          return 'bg-gray-50 text-gray-500 border border-gray-200'
  }
}

onMounted(loadTables)
</script>