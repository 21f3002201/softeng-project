<template>
  <div class="min-h-screen bg-gray-50">

    <!-- Topbar -->
    <header class="sticky top-0 z-30 bg-white border-b border-gray-200 px-4 py-3 flex items-center justify-between gap-3">
      <div class="flex items-center gap-3 min-w-0">
        <div class="w-8 h-8 rounded-lg bg-indigo-100 flex items-center justify-center text-lg shrink-0">🏪</div>
        <div class="min-w-0">
          <div class="text-sm font-semibold text-gray-900 truncate">{{ restaurantName }}</div>
          <div class="text-xs text-gray-500">Takeaway • {{ customerPhone }}</div>
        </div>
      </div>
      <!-- Cart badge -->
      <button v-if="activeView === 'menu' && cart.length > 0" @click="activeView = 'cart'"
        class="relative shrink-0 px-3 py-1.5 rounded-xl bg-indigo-600 text-white text-sm font-medium flex items-center gap-2">
        🛒 <span>{{ cartCount }}</span>
        <span class="text-xs opacity-80">₹{{ cartTotal.toFixed(0) }}</span>
      </button>
    </header>

    <main class="max-w-2xl mx-auto px-4 py-5 space-y-5">

      <!-- ── MENU VIEW ──────────────────────────────────── -->
      <section v-if="activeView === 'menu'" class="space-y-4">
        <div class="space-y-2">
          <input v-model="menuSearch" type="search" placeholder="Search dishes…"
            class="w-full px-4 py-2.5 rounded-xl border border-gray-200 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200 shadow-sm" />
          
          <div v-if="semanticActive" class="flex flex-wrap gap-2 items-center text-xs">
            <p v-if="semanticLoading" class="text-indigo-600">
              🔍 Searching "{{ menuSearch.trim() }}"…
            </p>
            <p v-else-if="semanticActive && !semanticError" class="text-indigo-600">
              ✓ Semantic search for "{{ menuSearch.trim() }}"
            </p>
            <p v-if="semanticError" class="text-amber-600">
              {{ semanticError }}. Using text search.
            </p>
            <p v-if="semanticFallbackMode && semanticActive" class="text-amber-600">
              Using fallback text search.
            </p>
          </div>
        </div>

        <div v-if="menuLoading" class="py-16 text-center text-gray-400">Loading menu…</div>

        <div v-else class="space-y-2">
          <button v-for="item in filteredMenu" :key="item.id" type="button"
            class="w-full flex items-center gap-4 bg-white rounded-2xl border border-gray-200 p-3 text-left hover:border-indigo-200 hover:shadow-sm transition"
            @click="addToCart(item)">
            <div class="w-16 h-16 rounded-xl bg-gray-100 overflow-hidden shrink-0 flex items-center justify-center">
              <img v-if="item.image_base64 && item.image_base64.length > 10"
                :src="item.image_base64.startsWith('data:') ? item.image_base64 : `data:image/jpeg;base64,${item.image_base64}`"
                class="w-full h-full object-cover" alt="" />
              <span v-else class="text-2xl">🍽️</span>
            </div>
            <div class="flex-1 min-w-0">
              <div class="flex items-baseline gap-2">
                <div class="font-semibold text-gray-900 text-sm">{{ item.name }}</div>
                <span v-if="item.similarity !== undefined" class="text-xs text-indigo-600 shrink-0">
                  {{ Math.round(item.similarity * 100) }}%
                </span>
              </div>
              <div v-if="item.description" class="text-xs text-gray-500 truncate mt-0.5">{{ item.description }}</div>
              <div class="text-sm font-bold text-indigo-600 mt-1">₹{{ item.price.toFixed(2) }}</div>
            </div>
            <!-- Qty badge if in cart -->
            <div class="shrink-0">
              <span v-if="cartQty(item.id) > 0"
                class="inline-flex items-center justify-center w-7 h-7 rounded-full bg-indigo-600 text-white text-sm font-bold">
                {{ cartQty(item.id) }}
              </span>
              <span v-else
                class="inline-flex items-center justify-center w-7 h-7 rounded-full bg-indigo-50 text-indigo-700 text-lg font-bold">+</span>
            </div>
          </button>
          <p v-if="filteredMenu.length === 0" class="py-10 text-center text-gray-400">No items found</p>
        </div>
      </section>

      <!-- ── CART VIEW ──────────────────────────────────── -->
      <section v-else-if="activeView === 'cart'" class="space-y-4">
        <button @click="activeView = 'menu'" class="flex items-center gap-2 text-sm text-indigo-600 font-medium">
          ← Back to Menu
        </button>

        <div class="bg-white rounded-2xl border border-gray-200 overflow-hidden">
          <div class="px-5 py-4 border-b border-gray-100">
            <h2 class="text-base font-semibold text-gray-900">Your Order</h2>
          </div>

          <div class="p-4 space-y-3">
            <div v-for="(item, idx) in cart" :key="idx"
              class="flex items-center justify-between gap-3">
              <div class="flex-1 min-w-0">
                <div class="text-sm font-medium text-gray-900 truncate">{{ item.name }}</div>
                <div class="text-xs text-gray-500">₹{{ item.price.toFixed(2) }} each</div>
              </div>
              <div class="flex items-center gap-2 shrink-0">
                <button @click="decreaseQty(idx)"
                  class="w-7 h-7 rounded-full border border-gray-300 text-gray-600 hover:bg-gray-100 font-bold flex items-center justify-center">−</button>
                <span class="text-sm font-semibold w-5 text-center">{{ item.quantity }}</span>
                <button @click="increaseQty(idx)"
                  class="w-7 h-7 rounded-full border border-gray-300 text-gray-600 hover:bg-gray-100 font-bold flex items-center justify-center">+</button>
                <button @click="removeFromCart(idx)" class="text-red-400 hover:text-red-600 ml-1">✕</button>
              </div>
            </div>

            <div class="pt-3 border-t border-gray-100 space-y-1.5 text-sm">
              <div class="flex justify-between text-gray-500">
                <span>Subtotal</span><span>₹{{ cartTotal.toFixed(2) }}</span>
              </div>
              <div class="flex justify-between text-gray-500">
                <span>Tax (10%)</span><span>₹{{ (cartTotal * 0.1).toFixed(2) }}</span>
              </div>
              <div class="flex justify-between text-base font-bold text-gray-900">
                <span>Total</span><span>₹{{ (cartTotal * 1.1).toFixed(2) }}</span>
              </div>
            </div>

            <p v-if="orderError" class="text-red-500 text-xs">{{ orderError }}</p>

            <button @click="placeOrder" :disabled="orderSubmitting"
              class="w-full py-3 rounded-xl bg-indigo-600 text-white font-semibold text-sm hover:bg-indigo-700 disabled:opacity-60 transition">
              {{ orderSubmitting ? 'Placing Order…' : `Place Order • ₹${(cartTotal * 1.1).toFixed(2)}` }}
            </button>
          </div>
        </div>
      </section>

      <!-- ── ORDER TRACKING VIEW ────────────────────────── -->
      <section v-else-if="activeView === 'tracking'" class="space-y-4">

        <!-- Status card -->
        <div class="bg-white rounded-2xl border border-gray-200 p-6 text-center space-y-4">
          <div class="text-5xl">{{ statusEmoji }}</div>
          <div>
            <h2 class="text-lg font-bold text-gray-900">{{ statusLabel }}</h2>
            <p class="text-sm text-gray-500 mt-1">{{ statusSubtitle }}</p>
          </div>

          <!-- Progress bar -->
          <div class="flex items-center gap-2">
            <div v-for="(stage, i) in stages" :key="i"
              class="flex-1 h-2 rounded-full transition-all duration-500"
              :class="stageIndex >= i ? 'bg-indigo-500' : 'bg-gray-200'">
            </div>
          </div>
          <div class="flex justify-between text-xs text-gray-400">
            <span>Placed</span><span>Preparing</span><span>Ready</span>
          </div>
        </div>

        <!-- Order items -->
        <div class="bg-white rounded-2xl border border-gray-200 overflow-hidden">
          <div class="px-5 py-4 border-b border-gray-100 flex items-center justify-between">
            <h3 class="text-sm font-semibold text-gray-900">Order Details</h3>
            <span class="text-xs text-gray-400">#{{ orderGroupId?.slice(0,8).toUpperCase() }}</span>
          </div>
          <div class="p-4 space-y-2">
            <div v-for="item in orderStatus?.items" :key="item.order_id"
              class="flex items-center justify-between text-sm">
              <span class="text-gray-700">{{ item.quantity }}× {{ item.name }}</span>
              <div class="flex items-center gap-2">
                <span class="font-medium text-gray-900">₹{{ item.amount.toFixed(2) }}</span>
                <span class="inline-flex px-2 py-0.5 rounded-full text-xs font-medium"
                  :class="itemStatusClass(item.status)">{{ item.status }}</span>
              </div>
            </div>
            <div class="pt-2 border-t border-gray-100 flex justify-between text-sm font-bold text-gray-900">
              <span>Total</span>
              <span>₹{{ orderStatus?.total.toFixed(2) }}</span>
            </div>
          </div>
        </div>

        <!-- CTA based on status -->
        <div v-if="overallStatus === 'ready'" class="bg-green-50 rounded-2xl border border-green-200 p-5 text-center space-y-3">
          <div class="text-3xl">🎉</div>
          <p class="text-sm font-semibold text-green-800">Your order is ready! Please collect it from the counter.</p>
          <button @click="activeView = 'payment'"
            class="w-full py-2.5 rounded-xl bg-green-600 text-white font-semibold text-sm hover:bg-green-700 transition">
            Proceed to Payment →
          </button>
        </div>

        <button v-if="overallStatus !== 'ready'" @click="pollStatus"
          class="w-full py-2.5 rounded-xl border border-gray-300 text-sm text-gray-600 font-medium hover:bg-gray-50 transition flex items-center justify-center gap-2">
          <span :class="polling ? 'animate-spin' : ''">🔄</span>
          {{ polling ? 'Refreshing…' : 'Refresh Status' }}
        </button>
      </section>

      <!-- ── PAYMENT VIEW ───────────────────────────────── -->
      <section v-else-if="activeView === 'payment'" class="space-y-4">

        <div class="bg-white rounded-2xl border border-gray-200 overflow-hidden">
          <div class="px-5 py-4 border-b border-gray-100">
            <h2 class="text-base font-semibold text-gray-900">Payment</h2>
            <p class="text-xs text-gray-500">Order #{{ orderGroupId?.slice(0,8).toUpperCase() }}</p>
          </div>

          <div class="p-5 space-y-4">
            <!-- Bill summary -->
            <div class="space-y-1.5 text-sm">
              <div v-for="item in orderStatus?.items" :key="item.order_id"
                class="flex justify-between text-gray-600">
                <span>{{ item.quantity }}× {{ item.name }}</span>
                <span>₹{{ item.amount.toFixed(2) }}</span>
              </div>
              <div class="pt-2 border-t border-gray-100 space-y-1">
                <div class="flex justify-between text-gray-500">
                  <span>Subtotal</span><span>₹{{ orderStatus?.subtotal.toFixed(2) }}</span>
                </div>
                <div class="flex justify-between text-gray-500">
                  <span>Tax (10%)</span><span>₹{{ orderStatus?.tax.toFixed(2) }}</span>
                </div>
                <div class="flex justify-between text-base font-bold text-gray-900">
                  <span>Total</span><span>₹{{ orderStatus?.total.toFixed(2) }}</span>
                </div>
              </div>
            </div>

            <!-- Feedback -->
            <div class="space-y-2 border-t border-gray-100 pt-3">
              <p class="text-xs font-semibold text-gray-600 uppercase tracking-wide">How was your experience?</p>
              <div class="flex items-center gap-1">
                <button v-for="star in 5" :key="star" type="button"
                  class="text-2xl transition"
                  :class="feedbackRating >= star ? 'text-yellow-400' : 'text-gray-300 hover:text-yellow-300'"
                  @click="feedbackRating = star">★</button>
              </div>
              <textarea v-model="feedbackComment" rows="2"
                placeholder="Any comments? (optional)"
                class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm resize-none focus:outline-none focus:ring-2 focus:ring-indigo-200" />
            </div>

            <!-- Payment method -->
            <div class="space-y-2 border-t border-gray-100 pt-3">
              <p class="text-xs font-semibold text-gray-600 uppercase tracking-wide">Payment Method</p>
              <div class="grid grid-cols-3 gap-2">
                <button v-for="method in paymentMethods" :key="method.value" type="button"
                  class="flex flex-col items-center gap-1 p-3 rounded-xl border-2 text-sm font-medium transition"
                  :class="selectedPayment === method.value
                    ? 'border-indigo-500 bg-indigo-50 text-indigo-700'
                    : 'border-gray-200 text-gray-600 hover:border-gray-300'"
                  @click="selectedPayment = method.value">
                  <span class="text-xl">{{ method.icon }}</span>
                  <span>{{ method.label }}</span>
                </button>
              </div>
            </div>

            <p v-if="payError" class="text-red-500 text-xs">{{ payError }}</p>

            <button @click="submitPayment" :disabled="!selectedPayment || paying"
              class="w-full py-3 rounded-xl bg-indigo-600 text-white font-semibold text-sm hover:bg-indigo-700 disabled:opacity-60 transition">
              {{ paying ? 'Processing…' : `Pay ₹${orderStatus?.total.toFixed(2)}` }}
            </button>
          </div>
        </div>
      </section>

      <!-- ── DONE VIEW ──────────────────────────────────── -->
      <section v-else-if="activeView === 'done'" class="space-y-4">
        <div class="bg-white rounded-2xl border border-gray-200 p-8 text-center space-y-4">
          <div class="text-6xl">🙏</div>
          <h2 class="text-xl font-bold text-gray-900">Thank You!</h2>
          <p class="text-sm text-gray-500">Payment confirmed. Enjoy your meal!</p>
          <div class="bg-gray-50 rounded-xl p-4 text-sm text-gray-600 space-y-1">
            <div class="flex justify-between">
              <span>Order</span>
              <span class="font-mono">#{{ orderGroupId?.slice(0,8).toUpperCase() }}</span>
            </div>
            <div class="flex justify-between">
              <span>Payment</span>
              <span class="font-medium">{{ selectedPayment?.toUpperCase() }}</span>
            </div>
            <div class="flex justify-between font-bold text-gray-900">
              <span>Total Paid</span>
              <span>₹{{ orderStatus?.total.toFixed(2) }}</span>
            </div>
          </div>
          <button @click="startOver"
            class="w-full py-2.5 rounded-xl bg-indigo-600 text-white font-semibold text-sm hover:bg-indigo-700 transition">
            Place Another Order
          </button>
        </div>
      </section>

    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '../../composables/useApi'

const route  = useRoute()
const router = useRouter()

// ── Route params ──────────────────────────────────────────────────────────────
const restaurantId   = ref(String(route.query.rid   ?? ''))
const customerPhone  = ref(String(route.query.phone ?? ''))
const restaurantName = ref(String(route.query.name  ?? 'Restaurant'))

// ── View state ────────────────────────────────────────────────────────────────
type View = 'menu' | 'cart' | 'tracking' | 'payment' | 'done'
const activeView = ref<View>('menu')

// ── Types ─────────────────────────────────────────────────────────────────────
type MenuItem   = { id: string; name: string; description: string | null; price: number; image_base64: string; similarity?: number }
type CartItem   = MenuItem & { quantity: number }
type OrderItem  = { order_id: string; name: string; quantity: number; price: number; amount: number; status: string }
type OrderStatusResponse = {
  order_group_id: string; overall_status: string
  items: OrderItem[]; subtotal: number; tax_rate: number; tax: number; total: number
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

// ── Menu ──────────────────────────────────────────────────────────────────────
const menuItems   = ref<MenuItem[]>([])
const menuLoading = ref(true)
const menuSearch  = ref('')
const semanticResults = ref<MenuItem[]>([])
const semanticLoading = ref(false)
const semanticError = ref('')
const semanticFallbackMode = ref(false)
let semanticSearchTimer: ReturnType<typeof setTimeout> | null = null

const semanticActive = computed(() => menuSearch.value.trim().length >= 2)

const filteredMenu = computed(() => {
  if (!semanticActive.value) {
    const q = menuSearch.value.trim().toLowerCase()
    if (!q) return menuItems.value
    return menuItems.value.filter((i) => i.name.toLowerCase().includes(q))
  }
  if (semanticError.value || semanticResults.value.length === 0) {
    const q = menuSearch.value.trim().toLowerCase()
    if (!q) return menuItems.value
    return menuItems.value.filter((i) => i.name.toLowerCase().includes(q))
  }
  return semanticResults.value
})

async function runSemanticSearch(query: string) {
  semanticLoading.value = true
  semanticError.value = ""
  try {
    const { data } = await api.get<SemanticSearchResponse>("/ai/semantic/search", {
      params: {
        query,
        restaurant_id: restaurantId.value ?? undefined,
        limit: 12,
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
    // Merge back the full data from menuItems to preserve images and descriptions
    semanticResults.value = semanticResults.value.map((result) => {
      const fullItem = menuItems.value.find((m) => m.id === result.id)
      return fullItem ? { ...fullItem, similarity: result.similarity } : result
    })
  } catch {
    semanticError.value = "Semantic search unavailable right now"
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
  if (!restaurantId.value) { router.push('/customer'); return }
  menuLoading.value = true
  try {
    const { data } = await api.get<MenuItem[]>(`/customer/menu/${restaurantId.value}`)
    menuItems.value = data
  } finally {
    menuLoading.value = false
  }
}

// ── Cart ──────────────────────────────────────────────────────────────────────
const cart = ref<CartItem[]>([])

const cartCount = computed(() => cart.value.reduce((s, i) => s + i.quantity, 0))
const cartTotal = computed(() => cart.value.reduce((s, i) => s + i.price * i.quantity, 0))

function cartQty(itemId: string) {
  return cart.value.find((c) => c.id === itemId)?.quantity ?? 0
}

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

// ── Place order ───────────────────────────────────────────────────────────────
const orderError      = ref('')
const orderSubmitting = ref(false)
const orderGroupId    = ref<string | null>(null)

async function placeOrder() {
  orderError.value      = ''
  orderSubmitting.value = true
  try {
    const { data } = await api.post('/customer/orders', {
      restaurant_id:  restaurantId.value,
      customer_ph_no: customerPhone.value,
      items: cart.value.map((c) => ({ menu_id: c.id, quantity: c.quantity })),
    })
    orderGroupId.value = data.order_group_id
    cart.value         = []
    activeView.value   = 'tracking'
    await pollStatus()
    startPolling()
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } } }
    orderError.value = err?.response?.data?.detail ?? 'Failed to place order.'
  } finally {
    orderSubmitting.value = false
  }
}

// ── Order tracking ────────────────────────────────────────────────────────────
const orderStatus   = ref<OrderStatusResponse | null>(null)
const overallStatus = ref('pending')
const polling       = ref(false)
let   pollTimer: ReturnType<typeof setInterval> | null = null

const stages = ['pending', 'preparing', 'ready']
const stageIndex = computed(() => stages.indexOf(overallStatus.value))

const statusEmoji = computed(() => {
  if (overallStatus.value === 'pending')   return '⏳'
  if (overallStatus.value === 'preparing') return '👨‍🍳'
  if (overallStatus.value === 'ready')     return '✅'
  return '📦'
})

const statusLabel = computed(() => {
  if (overallStatus.value === 'pending')   return 'Order Received'
  if (overallStatus.value === 'preparing') return 'Kitchen is Cooking'
  if (overallStatus.value === 'ready')     return 'Ready for Pickup!'
  return 'Processing'
})

const statusSubtitle = computed(() => {
  if (overallStatus.value === 'pending')   return 'Your order has been sent to the kitchen.'
  if (overallStatus.value === 'preparing') return 'Your food is being prepared. Hang tight!'
  if (overallStatus.value === 'ready')     return 'Your order is ready! Please collect from the counter.'
  return ''
})

async function pollStatus() {
  if (!orderGroupId.value) return
  polling.value = true
  try {
    const { data } = await api.get<OrderStatusResponse>(`/customer/orders/${orderGroupId.value}`)
    orderStatus.value   = data
    overallStatus.value = data.overall_status
    if (data.overall_status === 'ready') {
      stopPolling()
    }
  } finally {
    polling.value = false
  }
}

function startPolling() {
  pollTimer = setInterval(pollStatus, 10000)  // every 10 seconds
}

function stopPolling() {
  if (pollTimer) { clearInterval(pollTimer); pollTimer = null }
}

// ── Payment & feedback ────────────────────────────────────────────────────────
const feedbackRating   = ref(0)
const feedbackComment  = ref('')
const selectedPayment  = ref<string | null>(null)
const paying           = ref(false)
const payError         = ref('')

const paymentMethods = [
  { value: 'cash', label: 'Cash', icon: '💵' },
  { value: 'card', label: 'Card', icon: '💳' },
  { value: 'upi',  label: 'UPI',  icon: '📱' },
]

async function submitPayment() {
  if (!selectedPayment.value || !orderGroupId.value) return
  paying.value  = true
  payError.value = ''

  try {
    // Submit feedback first (non-blocking)
    if (feedbackRating.value || feedbackComment.value.trim()) {
      await api.post('/customer/feedback', {
        restaurant_id:  restaurantId.value,
        order_group_id: orderGroupId.value,
        rating:         feedbackRating.value || null,
        comment:        feedbackComment.value.trim() || null,
      }).catch(() => {/* feedback failure is non-critical */})
    }

    // Process payment
    await api.post('/customer/payment', {
      restaurant_id:  restaurantId.value,
      order_group_id: orderGroupId.value,
      payment_method: selectedPayment.value,
    })

    activeView.value = 'done'
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } } }
    payError.value = err?.response?.data?.detail ?? 'Payment failed.'
  } finally {
    paying.value = false
  }
}

function itemStatusClass(s: string) {
  const map: Record<string, string> = {
    pending:   'bg-yellow-50 text-yellow-700',
    preparing: 'bg-blue-50 text-blue-700',
    ready:     'bg-green-50 text-green-700',
    completed: 'bg-indigo-50 text-indigo-600',
    done:      'bg-gray-100 text-gray-500',
  }
  return map[s] ?? 'bg-gray-100 text-gray-500'
}

function startOver() {
  orderGroupId.value    = null
  orderStatus.value     = null
  overallStatus.value   = 'pending'
  feedbackRating.value  = 0
  feedbackComment.value = ''
  selectedPayment.value = null
  activeView.value      = 'menu'
}

onMounted(async () => {
  await loadMenu()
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

onUnmounted(stopPolling)
</script>