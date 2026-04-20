<template>
  <div class="min-h-screen bg-gray-50">
    <AdminTopbar title="Waiter Dashboard" :subtitle="`${userName} · Table Management`" />

    <main class="px-6 py-6 max-w-7xl mx-auto space-y-6">

      <!-- ── TABLE GRID ──────────────────────────────────── -->
      <section v-if="activeView === 'tables'" class="space-y-4">
        <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
          <div>
            <h2 class="text-2xl font-bold text-gray-900">Table Management</h2>
            <p class="text-sm text-gray-500">Select a table to take orders or update status.</p>
          </div>
          <div class="flex items-center gap-4 text-sm text-gray-600">
            <span class="flex items-center gap-1.5">
              <span class="w-3 h-3 rounded-full border-2 border-gray-300 bg-white inline-block"></span>Available
            </span>
            <span class="flex items-center gap-1.5">
              <span class="w-3 h-3 rounded-full bg-green-400 inline-block"></span>Occupied
            </span>
            <span class="flex items-center gap-1.5">
              <span class="w-3 h-3 rounded-full bg-red-300 inline-block"></span>Bill Req
            </span>
          </div>
        </div>

        <div v-if="tablesLoading" class="py-20 text-center text-gray-400">Loading tables…</div>
        <div v-else class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
          <button
            v-for="table in tables" :key="table.id"
            type="button"
            class="rounded-2xl border-2 bg-white p-5 text-left transition min-h-[160px] flex flex-col justify-between shadow-sm hover:shadow-md"
            :class="tableCardClass(table)"
            @click="selectTable(table)"
          >
            <div class="flex items-start justify-between">
              <span class="text-xl font-bold text-gray-800">{{ table.id }}</span>
              <span class="flex items-center gap-1 text-xs text-gray-400">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="1.5" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round"
                    d="M15 19.128a9.38 9.38 0 002.625.372 9.337 9.337 0 004.121-.952 4.125 4.125 0 00-7.533-2.493M15 19.128v-.003c0-1.113-.285-2.16-.786-3.07M15 19.128v.106A12.318 12.318 0 018.624 21c-2.331 0-4.512-.645-6.374-1.766l-.001-.109a6.375 6.375 0 0111.964-3.07M12 6.375a3.375 3.375 0 11-6.75 0 3.375 3.375 0 016.75 0zm8.25 2.25a2.625 2.625 0 11-5.25 0 2.625 2.625 0 015.25 0z" />
                </svg>
                {{ table.seats }}
              </span>
            </div>
            <span class="text-xs font-semibold tracking-widest uppercase mt-auto"
              :class="tableStatusTextClass(table.status)">
              {{ table.status === 'EMPTY' ? 'Empty' : table.status === 'OCCUPIED' ? 'Occupied' : 'Bill Req' }}
            </span>
          </button>
        </div>
      </section>

      <!-- ── ORDER VIEW ──────────────────────────────────── -->
      <section v-else-if="activeView === 'order'" class="space-y-6">
        <div class="flex items-center justify-between flex-wrap gap-3">
          <div>
            <button @click="backToTables"
              class="flex items-center gap-2 text-sm text-indigo-600 hover:text-indigo-800 font-medium mb-2">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
              </svg>
              Back to Tables
            </button>
            <h2 class="text-2xl font-bold text-gray-900">{{ selectedTable?.id }} — Take Order</h2>
            <p class="text-sm text-gray-500">{{ selectedTable?.seats }} seats</p>
          </div>
          <button v-if="cart.length > 0" @click="submitOrder" :disabled="orderSubmitting"
            class="px-5 py-2.5 rounded-xl bg-indigo-600 text-white font-medium hover:bg-indigo-700 disabled:opacity-60 transition flex items-center gap-2">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            {{ orderSubmitting ? 'Placing…' : `Place Order (${cartCount} items)` }}
          </button>
        </div>

        <!-- Success toast banner -->
        <Transition enter-active-class="transition duration-300 ease-out"
          enter-from-class="opacity-0 -translate-y-2" enter-to-class="opacity-100 translate-y-0"
          leave-active-class="transition duration-200 ease-in"
          leave-from-class="opacity-100" leave-to-class="opacity-0">
          <div v-if="orderSuccess"
            class="flex items-center gap-3 px-5 py-3 rounded-xl bg-green-50 border border-green-200 text-green-800 text-sm font-medium">
            <svg class="w-5 h-5 text-green-500 shrink-0" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
            </svg>
            {{ orderSuccess }}
          </div>
        </Transition>

        <div class="hidden"><!-- spacer --></div
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <!-- Menu list -->
          <div class="lg:col-span-2 space-y-3">
            <div class="space-y-2">
              <input v-model="menuSearch" type="search" placeholder="Search menu…"
                class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200" />
              
              <div class="flex flex-wrap gap-2 items-center text-xs">
                <p v-if="semanticActive && semanticLoading" class="text-indigo-600">
                  🔍 Semantic search active for "{{ menuSearch.trim() }}"…
                </p>
                <p v-else-if="semanticActive" class="text-indigo-600">
                  ✓ Semantic search active for "{{ menuSearch.trim() }}"
                </p>
                <p v-if="semanticError" class="text-amber-600">
                  {{ semanticError }}. Showing text search results.
                </p>
                <p v-if="semanticFallbackMode && semanticActive" class="text-amber-600">
                  Using fallback text search (embedding unavailable).
                </p>
              </div>
            </div>

            <div v-if="menuLoading" class="py-10 text-center text-gray-400">Loading menu…</div>
            <div v-else class="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <button v-for="item in filteredMenu" :key="item.id" type="button"
                class="flex items-center gap-3 bg-white rounded-xl border border-gray-200 p-3 text-left hover:border-indigo-300 hover:shadow-sm transition"
                @click="addToCart(item)">
                <div class="w-14 h-14 rounded-lg bg-gray-100 overflow-hidden shrink-0 flex items-center justify-center">
                  <img v-if="item.image_base64 && item.image_base64.length > 10"
                    :src="item.image_base64.startsWith('data:') ? item.image_base64 : `data:image/jpeg;base64,${item.image_base64}`"
                    class="w-full h-full object-cover" alt="" />
                  <span v-else class="text-2xl">🍽️</span>
                </div>
                <div class="flex-1 min-w-0">
                  <div class="flex items-baseline gap-2">
                    <div class="text-sm font-semibold text-gray-900 truncate">{{ item.name }}</div>
                    <span v-if="item.similarity !== undefined" class="text-xs text-indigo-600 shrink-0">
                      {{ Math.round(item.similarity * 100) }}%
                    </span>
                  </div>
                  <div v-if="item.description" class="text-xs text-gray-500 truncate">{{ item.description }}</div>
                  <div class="text-sm font-bold text-indigo-600 mt-1">₹{{ item.price.toFixed(2) }}</div>
                </div>
                <span class="shrink-0 w-7 h-7 rounded-full bg-indigo-50 text-indigo-700 text-lg font-bold flex items-center justify-center">+</span>
              </button>
              <p v-if="filteredMenu.length === 0" class="col-span-2 py-10 text-center text-gray-400">No items found</p>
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
              <div v-for="(item, idx) in cart" :key="idx" class="flex items-center justify-between gap-3">
                <div class="flex-1 min-w-0">
                  <div class="text-sm font-medium text-gray-900 truncate">{{ item.name }}</div>
                  <div class="text-xs text-gray-500">₹{{ item.price.toFixed(2) }} each</div>
                </div>
                <div class="flex items-center gap-1.5 shrink-0">
                  <button @click="decreaseQty(idx)"
                    class="w-6 h-6 rounded-full border border-gray-300 text-gray-600 hover:bg-gray-100 font-bold flex items-center justify-center text-sm">−</button>
                  <span class="text-sm font-semibold w-5 text-center">{{ item.quantity }}</span>
                  <button @click="increaseQty(idx)"
                    class="w-6 h-6 rounded-full border border-gray-300 text-gray-600 hover:bg-gray-100 font-bold flex items-center justify-center text-sm">+</button>
                  <button @click="removeFromCart(idx)" class="text-red-400 hover:text-red-600 ml-1">
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12" />
                    </svg>
                  </button>
                </div>
              </div>

              <div class="pt-2">
                <label class="block text-xs font-medium text-gray-600 mb-1">Customer Phone *</label>
                <input v-model="customerPhone" type="tel"
                  class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                  placeholder="e.g. 9876543210" />
              </div>

              <div class="pt-2 border-t border-gray-100 flex items-center justify-between text-sm font-semibold text-gray-900">
                <span>Total</span>
                <span>₹{{ cartTotal.toFixed(2) }}</span>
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
                    <span class="inline-flex px-2.5 py-1 rounded-full text-xs font-medium" :class="orderStatusClass(order.status)">
                      {{ order.status }}
                    </span>
                  </td>
                  <td class="px-5 py-3 text-right">
                    <button v-if="order.status === 'ready'" @click="markServed(order.id)"
                      class="text-xs font-medium text-green-600 hover:text-green-800">Mark Served</button>
                    <button v-else-if="order.status === 'pending'" @click="markCancelled(order.id)"
                      class="text-xs font-medium text-red-500 hover:text-red-700">Cancel</button>
                    <span v-else-if="order.status === 'completed'"
                      class="text-xs font-medium text-indigo-500">✓ Served</span>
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
import { ref, computed, onMounted, watch } from 'vue'
import AdminTopbar from '../../components/admin/AdminTopbar.vue'
import { api } from '../../composables/useApi'
import { useAuthStore } from '../../stores/auth'

const auth         = useAuthStore()
const restaurantId = localStorage.getItem('restaurant_id') ?? ''
const userName     = computed(() => auth.name ?? 'Waiter')

// ── Types ─────────────────────────────────────────────────────────────────────
type WaiterTable  = { id: string; seats: number; status: 'EMPTY' | 'OCCUPIED' | 'BILL_REQUESTED' }
type MenuItem     = { id: string; name: string; description: string | null; price: number; image_base64: string; similarity?: number }
type CartItem     = MenuItem & { quantity: number }
type ActiveOrder  = {
  id: string; menu_id: string; menu_name: string; price: number
  quantity: number; table_no: number; status: string; order_group_id: string | null
}

type SemanticSearchDish = {
  id: string
  name: string
  price: number
  similarity: number
}

type SemanticSearchResponse = {
  query: string
  results: SemanticSearchDish[]
}

type AiHealthResponse = {
  openai_check_ok: boolean
}

// ── View ──────────────────────────────────────────────────────────────────────
const activeView    = ref<'tables' | 'order'>('tables')
const selectedTable = ref<WaiterTable | null>(null)

// ── Tables ────────────────────────────────────────────────────────────────────
const tables        = ref<WaiterTable[]>([])
const tablesLoading = ref(false)

async function loadTables() {
  if (!restaurantId) return
  tablesLoading.value = true
  try {
    // Backend now returns array directly from the real tables DB table
    const { data } = await api.get<WaiterTable[]>(`/waiter/tables/${restaurantId}`)
    if (Array.isArray(data) && data.length > 0) {
      tables.value = data
    } else {
      // Fallback — no tables in DB yet
      tables.value = Array.from({ length: 4 }, (_, i) => ({
        id:     `T${i + 1}`,
        seats:  4,
        status: 'EMPTY' as const,
      }))
    }
  } finally {
    tablesLoading.value = false
  }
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

// ── Select table ──────────────────────────────────────────────────────────────
function tableNoFromId(tableId: string | undefined | null): number {
  if (!tableId) return 0
  return parseInt(String(tableId).replace(/\D/g, ''), 10)
}

async function selectTable(table: WaiterTable) {
  // Capture tableNo immediately as a plain number — never rely on reactive ref in async callbacks
  const tableNo = tableNoFromId(table.id)
  selectedTable.value = table
  activeView.value    = 'order'
  cart.value          = []
  orderError.value    = ''
  orderSuccess.value  = ''
  activeOrders.value  = []
  await Promise.all([loadMenu(), loadActiveOrdersForTable(tableNo)])
}

function backToTables() {
  selectedTable.value = null
  activeOrders.value  = []
  activeView.value    = 'tables'
  loadTables()
}

// ── Menu ──────────────────────────────────────────────────────────────────────
const menuItems        = ref<MenuItem[]>([])
const menuLoading      = ref(false)
const menuSearch       = ref('')
const semanticResults  = ref<MenuItem[]>([])
const semanticLoading  = ref(false)
const semanticError    = ref('')
const semanticFallbackMode = ref(false)
let semanticSearchTimer: ReturnType<typeof setTimeout> | null = null

const semanticActive = computed(() => menuSearch.value.trim().length >= 2)

const filteredMenu = computed(() => {
  const q = menuSearch.value.trim().toLowerCase()
  
  // If semantic search is active and has results, use those
  if (semanticActive.value && !semanticError.value && semanticResults.value.length > 0) {
    return semanticResults.value
  }
  
  // Otherwise use text-based filtering
  if (!q) return menuItems.value
  return menuItems.value.filter((i) => i.name.toLowerCase().includes(q))
})

async function runSemanticSearch(query: string) {
  semanticLoading.value = true
  semanticError.value = ""
  try {
    const { data } = await api.get<SemanticSearchResponse>("/ai/semantic/search", {
      params: {
        query,
        restaurant_id: restaurantId ?? undefined,
        limit: 20,
      },
    })
    semanticResults.value = data.results.map((row) => ({
      id: row.id,
      name: row.name,
      description: null,
      price: row.price,
      image_base64: '',
      similarity: row.similarity,
    }))
    // Merge back the full data from menuItems
    semanticResults.value = semanticResults.value.map((result) => {
      const fullItem = menuItems.value.find((m) => m.id === result.id)
      return fullItem ? { ...fullItem, similarity: result.similarity } : result
    })
  } catch {
    semanticError.value = "Semantic search unavailable"
    semanticResults.value = []
  } finally {
    semanticLoading.value = false
  }
}

async function checkSemanticMode() {
  try {
    const { data } = await api.get<AiHealthResponse>("/ai/health", {
      params: { deep_openai_check: true },
    })
    semanticFallbackMode.value = !data.openai_check_ok
  } catch {
    semanticFallbackMode.value = false
  }
}

async function loadMenu() {
  if (!restaurantId) return
  menuLoading.value = true
  try {
    const { data } = await api.get<MenuItem[]>(`/waiter/menu/${restaurantId}`)
    menuItems.value = data
    console.log(menuItems.value)
  } finally {
    menuLoading.value = false
  }
}

// ── Cart ──────────────────────────────────────────────────────────────────────
const cart           = ref<CartItem[]>([])
const customerPhone  = ref('')
const orderError     = ref('')
const orderSuccess   = ref('')
const orderSubmitting = ref(false)

const cartCount = computed(() => cart.value.reduce((s, i) => s + i.quantity, 0))
const cartTotal = computed(() => cart.value.reduce((s, i) => s + i.price * i.quantity, 0))

function addToCart(item: MenuItem) {
  const existing = cart.value.find((c) => c.id === item.id)
  if (existing) existing.quantity++
  else cart.value.push({ ...item, quantity: 1 })
}

function increaseQty(idx: number) { cart.value[idx].quantity++ }
function decreaseQty(idx: number) {
  if (cart.value[idx].quantity <= 1) removeFromCart(idx)
  else cart.value[idx].quantity--
}
function removeFromCart(idx: number) { cart.value.splice(idx, 1) }

async function submitOrder() {
  if (!customerPhone.value.trim()) { orderError.value = 'Please enter customer phone number.'; return }
  if (!selectedTable.value)        { orderError.value = 'No table selected.'; return }

  // Capture everything we need as plain values BEFORE any await
  const tableId      = selectedTable.value.id
  const tableNo      = tableNoFromId(tableId)
  const phone        = customerPhone.value.trim()
  const orderPayload = {
    restaurant_id:  restaurantId,
    table_no:       tableNo,
    customer_ph_no: phone,
    items: cart.value.map((c) => ({
      menu_id:        c.id,
      quantity:       c.quantity,
      table_no:       tableNo,
      customer_ph_no: phone,
    })),
  }

  orderError.value      = ''
  orderSuccess.value    = ''
  orderSubmitting.value = true

  try {
    await api.post('/waiter/orders', orderPayload)

    // Update state — use captured tableId, not reactive ref
    cart.value          = []
    customerPhone.value = ''
    orderSuccess.value  = '✅ Order placed! Kitchen has been notified.'

    // Mark table occupied in both places
    if (selectedTable.value) selectedTable.value.status = 'OCCUPIED'
    const t = tables.value.find((x) => x.id === tableId)
    if (t) t.status = 'OCCUPIED'

    // Use captured tableNo — never read selectedTable again
    await loadActiveOrdersForTable(tableNo)
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } } }
    orderError.value = err?.response?.data?.detail ?? 'Failed to place order.'
  } finally {
    orderSubmitting.value = false
  }
}

// ── Active orders ─────────────────────────────────────────────────────────────
const activeOrders = ref<ActiveOrder[]>([])

// Always takes tableNo as a parameter — never reads from selectedTable reactively
async function loadActiveOrdersForTable(tableNo: number) {
  if (!restaurantId || !tableNo) return
  try {
    const { data } = await api.get<ActiveOrder[]>(
      `/waiter/orders/${restaurantId}?table_no=${tableNo}`
    )
    activeOrders.value = data
  } catch {
    activeOrders.value = []
  }
}

async function markServed(orderId: string) {
  if (!selectedTable.value) return
  const tableNo = tableNoFromId(selectedTable.value.id)
  await api.patch(`/waiter/orders/${orderId}/status`, { status: 'completed' })
  await loadActiveOrdersForTable(tableNo)
}

async function markCancelled(orderId: string) {
  if (!selectedTable.value) return
  const tableNo = tableNoFromId(selectedTable.value.id)
  await api.patch(`/waiter/orders/${orderId}/status`, { status: 'cancelled' })
  await loadActiveOrdersForTable(tableNo)
}

function orderStatusClass(s: string) {
  const map: Record<string, string> = {
    pending:   'bg-yellow-50 text-yellow-700 border border-yellow-200',
    preparing: 'bg-blue-50 text-blue-700 border border-blue-200',
    ready:     'bg-green-50 text-green-700 border border-green-200',
    completed: 'bg-indigo-50 text-indigo-600 border border-indigo-200',  // served
    done:      'bg-gray-50 text-gray-400 border border-gray-200',         // paid
    cancelled: 'bg-red-50 text-red-700 border border-red-200',
  }
  return map[s] ?? 'bg-gray-50 text-gray-500 border border-gray-200'
}

onMounted(async () => {
  loadTables()
  await checkSemanticMode()
})

watch(menuSearch, (value) => {
  const query = value.trim()
  if (semanticSearchTimer) clearTimeout(semanticSearchTimer)

  if (query.length < 2) {
    semanticResults.value = []
    semanticError.value = ""
    semanticLoading.value = false
    return
  }

  semanticSearchTimer = setTimeout(() => {
    runSemanticSearch(query)
  }, 350)
})
</script>