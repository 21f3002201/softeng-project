<template>
  <div class="min-h-screen bg-gray-50">
    <AdminTopbar title="Cashier" subtitle="Billing & Payments" />

    <main class="px-6 py-6 max-w-7xl mx-auto">
      <div class="grid grid-cols-1 xl:grid-cols-3 gap-6">

        <!-- ── LEFT: Tables ─────────────────────────────── -->
        <div class="xl:col-span-2 bg-white rounded-2xl border border-gray-200">
          <div class="px-5 py-4 border-b border-gray-200 flex items-center justify-between">
            <h2 class="text-base font-semibold text-gray-900">Active Tables</h2>
            <button @click="loadTables"
              class="text-xs text-indigo-600 hover:text-indigo-800 font-medium flex items-center gap-1">
              <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/>
              </svg>
              Refresh
            </button>
          </div>

          <div v-if="tablesLoading" class="p-10 text-center text-gray-400">Loading tables…</div>
          <div v-else class="p-5">
            <div class="grid grid-cols-3 sm:grid-cols-4 lg:grid-cols-4 gap-3">
              <button
                v-for="table in tables" :key="table.id"
                type="button"
                class="rounded-xl border-2 p-4 text-center transition"
                :class="tableTileClass(table)"
                @click="selectTable(table)"
              >
                <div class="text-base font-bold"
                  :class="table.status === 'BILL_REQUESTED' ? 'text-red-700'
                    : table.status === 'OCCUPIED' ? 'text-green-700' : 'text-gray-400'">
                  {{ table.id }}
                </div>
                <div class="text-xs mt-1 font-medium"
                  :class="table.status === 'BILL_REQUESTED' ? 'text-red-600'
                    : table.status === 'OCCUPIED' ? 'text-green-600' : 'text-gray-400'">
                  {{ table.status === 'BILL_REQUESTED' ? 'Bill Due' : table.status === 'OCCUPIED' ? 'Occupied' : 'Empty' }}
                </div>
              </button>
            </div>
          </div>
        </div>

        <!-- ── RIGHT: Billing ────────────────────────────── -->
        <div class="bg-white rounded-2xl border border-gray-200 flex flex-col">
          <div class="px-5 py-4 border-b border-gray-200">
            <h2 class="text-base font-semibold text-gray-900">Billing Details</h2>
          </div>

          <!-- No table selected -->
          <div v-if="!selectedTable"
            class="flex-1 flex flex-col items-center justify-center p-8 text-center text-gray-400">
            <svg class="w-12 h-12 mb-3 text-gray-300" fill="none" stroke="currentColor" stroke-width="1.5" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round"
                d="M3.75 12h16.5m-16.5 3.75h16.5M3.75 19.5h16.5M5.625 4.5h12.75a1.875 1.875 0 010 3.75H5.625a1.875 1.875 0 010-3.75z"/>
            </svg>
            <p class="text-sm font-medium text-gray-500">Select an occupied table to view bill</p>
          </div>

          <!-- Bill loading -->
          <div v-else-if="billLoading" class="flex-1 flex items-center justify-center p-8 text-gray-400">
            Loading bill…
          </div>

          <!-- No active orders -->
          <div v-else-if="!bill"
            class="flex-1 flex flex-col items-center justify-center p-8 text-center text-gray-400">
            <p class="text-sm">No active orders for {{ selectedTable.id }}</p>
            <button @click="selectedTable = null" class="mt-3 text-xs text-indigo-600 hover:text-indigo-800">
              Deselect table
            </button>
          </div>

          <!-- Bill details -->
          <div v-else class="flex-1 flex flex-col">
            <div class="px-5 py-4 space-y-1 border-b border-gray-100">
              <div class="flex items-center justify-between">
                <div>
                  <h3 class="text-base font-bold text-gray-900">Table {{ bill.table_no }}</h3>
                  <p class="text-xs text-gray-500">
                    Order #{{ bill.order_group_id ? bill.order_group_id.slice(0,8).toUpperCase() : '—' }}
                  </p>
                </div>
                <span class="px-3 py-1 rounded-full text-xs font-medium bg-indigo-50 text-indigo-700 border border-indigo-200">
                  dine-in
                </span>
              </div>
            </div>

            <!-- Line items -->
            <div class="px-5 py-4 space-y-3 flex-1">
              <div v-for="item in bill.items" :key="item.order_id"
                class="flex items-start justify-between gap-3 text-sm">
                <div class="flex items-start gap-2">
                  <span class="text-xs font-bold text-gray-500 w-5 shrink-0">{{ item.quantity }}x</span>
                  <span class="text-gray-800">{{ item.name }}</span>
                </div>
                <span class="font-medium text-gray-900 shrink-0">
                  ₹{{ item.amount.toFixed(2) }}
                </span>
              </div>

              <div class="pt-3 border-t border-gray-100 space-y-1.5 text-sm">
                <div class="flex items-center justify-between text-gray-500">
                  <span>Subtotal</span>
                  <span>₹{{ bill.subtotal.toFixed(2) }}</span>
                </div>
                <div class="flex items-center justify-between text-gray-500">
                  <span>Tax ({{ (bill.tax_rate * 100).toFixed(0) }}%)</span>
                  <span>₹{{ bill.tax.toFixed(2) }}</span>
                </div>
                <div class="flex items-center justify-between text-base font-bold text-gray-900 pt-1">
                  <span>Total</span>
                  <span>₹{{ bill.total.toFixed(2) }}</span>
                </div>
              </div>

              <!-- Payment method -->
              <div v-if="!paymentDone" class="pt-3 space-y-3">
                <p class="text-xs font-semibold text-gray-600 uppercase tracking-wide">Payment Method</p>
                <div class="grid grid-cols-3 gap-2">
                  <button v-for="method in paymentMethods" :key="method.value"
                    type="button"
                    class="flex flex-col items-center gap-1.5 p-3 rounded-xl border-2 transition text-sm font-medium"
                    :class="selectedPayment === method.value
                      ? 'border-indigo-500 bg-indigo-50 text-indigo-700'
                      : 'border-gray-200 text-gray-600 hover:border-gray-300'"
                    @click="selectedPayment = method.value">
                    <span class="text-xl">{{ method.icon }}</span>
                    <span>{{ method.label }}</span>
                  </button>
                </div>
              </div>

              <!-- Feedback form — shown after payment -->
              <div v-else class="pt-3 space-y-3">
                <div class="flex flex-col items-center gap-1 text-center pb-1">
                  <span class="text-3xl">✅</span>
                  <p class="text-sm font-semibold text-green-700">Payment Received!</p>
                  <p class="text-xs text-gray-500">via {{ selectedPayment?.toUpperCase() }}</p>
                </div>

                <div class="border-t border-gray-100 pt-3 space-y-2">
                  <p class="text-xs font-semibold text-gray-600 uppercase tracking-wide">Customer Feedback</p>

                  <!-- Star rating -->
                  <div class="flex items-center gap-1">
                    <button v-for="star in 5" :key="star" type="button"
                      class="text-2xl transition"
                      :class="feedbackRating >= star ? 'text-yellow-400' : 'text-gray-300 hover:text-yellow-300'"
                      @click="feedbackRating = star">★</button>
                    <span class="text-xs text-gray-400 ml-1">{{ feedbackRating ? feedbackRating + '/5' : '' }}</span>
                  </div>

                  <!-- Comment -->
                  <textarea v-model="feedbackComment" rows="3"
                    placeholder="Any comments about the food or service? (optional)"
                    class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm resize-none focus:outline-none focus:ring-2 focus:ring-indigo-200" />

                  <button @click="submitFeedback" :disabled="feedbackSubmitting || feedbackSubmitted"
                    class="w-full py-2 rounded-xl text-sm font-medium transition"
                    :class="feedbackSubmitted
                      ? 'bg-green-50 text-green-700 border border-green-200'
                      : 'bg-gray-900 text-white hover:bg-gray-800 disabled:opacity-60'">
                    {{ feedbackSubmitted ? '✓ Feedback Submitted' : feedbackSubmitting ? 'Submitting…' : 'Submit Feedback' }}
                  </button>
                </div>
              </div>
            </div>

            <!-- Actions -->
            <div class="px-5 pb-5 space-y-2">
              <button v-if="!paymentDone"
                @click="processPayment"
                :disabled="!selectedPayment || paying"
                class="w-full py-3 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white font-semibold text-sm disabled:opacity-50 transition">
                {{ paying ? 'Processing…' : `Pay ₹${bill.total.toFixed(2)}` }}
              </button>

              <div v-if="paymentDone" class="grid grid-cols-2 gap-2">
                <button @click="downloadReceipt"
                  class="py-2.5 rounded-xl border border-gray-300 text-sm font-medium text-gray-700 hover:bg-gray-50 transition flex items-center justify-center gap-2">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"/>
                  </svg>
                  Receipt
                </button>
                <button @click="resetBilling"
                  class="py-2.5 rounded-xl bg-gray-900 text-white text-sm font-medium hover:bg-gray-800 transition">
                  Next Table
                </button>
              </div>

              <p v-if="payError" class="text-red-500 text-xs text-center">{{ payError }}</p>
            </div>
          </div>
        </div>

      </div>
    </main>

    <!-- Receipt modal -->
    <Teleport to="body">
      <div v-if="showReceipt" class="fixed inset-0 z-50 flex items-center justify-center">
        <div class="absolute inset-0 bg-black/50" @click="showReceipt = false" />
        <div class="relative bg-white rounded-2xl shadow-2xl w-[340px] p-6 space-y-4 font-mono text-sm">
          <div class="text-center space-y-1">
            <div class="text-lg font-bold">RestroOps</div>
            <div class="text-xs text-gray-500">{{ new Date().toLocaleString() }}</div>
            <div class="text-xs text-gray-500">Table {{ bill?.table_no }}</div>
          </div>

          <div class="border-t border-dashed border-gray-300 pt-3 space-y-1.5">
            <div v-for="item in bill?.items" :key="item.order_id"
              class="flex justify-between">
              <span>{{ item.quantity }}x {{ item.name }}</span>
              <span>₹{{ item.amount.toFixed(2) }}</span>
            </div>
          </div>

          <div class="border-t border-dashed border-gray-300 pt-3 space-y-1">
            <div class="flex justify-between text-gray-500">
              <span>Subtotal</span><span>₹{{ bill?.subtotal.toFixed(2) }}</span>
            </div>
            <div class="flex justify-between text-gray-500">
              <span>Tax ({{ bill ? (bill.tax_rate * 100).toFixed(0) : 0 }}%)</span>
              <span>₹{{ bill?.tax.toFixed(2) }}</span>
            </div>
            <div class="flex justify-between font-bold text-base">
              <span>TOTAL</span><span>₹{{ bill?.total.toFixed(2) }}</span>
            </div>
            <div class="flex justify-between text-gray-500 text-xs pt-1">
              <span>Payment</span><span>{{ selectedPayment?.toUpperCase() }}</span>
            </div>
          </div>

          <div class="text-center text-xs text-gray-400 pt-2">
            Thank you for dining with us! 🙏
          </div>

          <button @click="printReceipt"
            class="w-full py-2.5 rounded-xl bg-gray-900 text-white font-semibold text-sm hover:bg-gray-800 transition">
            🖨️ Print
          </button>
          <button @click="showReceipt = false"
            class="w-full py-2 text-xs text-gray-500 hover:text-gray-700">
            Close
          </button>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import AdminTopbar from '../../components/admin/AdminTopbar.vue'
import { api } from '../../composables/useApi'

const restaurantId = localStorage.getItem('restaurant_id') ?? ''

// ── Types ─────────────────────────────────────────────────────────────────────
type CashierTable = { id: string; seats: number; status: 'OCCUPIED' | 'EMPTY' | 'BILL_REQUESTED'; table_no: number }
type BillItem     = { order_id: string; name: string; quantity: number; unit_price: number; amount: number }
type Bill         = {
  table_no: number; order_group_id: string | null
  items: BillItem[]; subtotal: number; tax_rate: number; tax: number; total: number
}

// ── Tables ────────────────────────────────────────────────────────────────────
const tables        = ref<CashierTable[]>([])
const tablesLoading = ref(false)
const selectedTable = ref<CashierTable | null>(null)

async function loadTables() {
  if (!restaurantId) return
  tablesLoading.value = true
  try {
    const { data } = await api.get<CashierTable[]>(`/cashier/tables/${restaurantId}`)
    // Backend returns array directly from real tables DB table
    tables.value = Array.isArray(data) ? data : []
  } finally {
    tablesLoading.value = false
  }
}

function tableTileClass(table: CashierTable) {
  const isSelected = selectedTable.value?.id === table.id
  if (table.status === 'BILL_REQUESTED') {
    return isSelected
      ? 'border-red-400 ring-2 ring-red-100 bg-red-50'
      : 'border-red-300 bg-red-50/60 hover:border-red-400 animate-pulse'
  }
  if (table.status === 'OCCUPIED') {
    return isSelected
      ? 'border-indigo-400 ring-2 ring-indigo-100 bg-indigo-50'
      : 'border-green-200 bg-green-50/60 hover:border-green-300'
  }
  return isSelected
    ? 'border-gray-400 ring-2 ring-gray-100 bg-gray-50'
    : 'border-gray-200 hover:border-gray-300 opacity-60'
}

async function selectTable(table: CashierTable) {
  selectedTable.value = table
  bill.value          = null
  paymentDone.value   = false
  selectedPayment.value = null
  payError.value      = ''
  feedbackRating.value  = 0
  feedbackComment.value = ''
  feedbackSubmitted.value = false
  // Open bill for both OCCUPIED and BILL_REQUESTED tables
  if (table.status === 'OCCUPIED' || table.status === 'BILL_REQUESTED') {
    await loadBill(table.table_no)
  }
}

// ── Bill ──────────────────────────────────────────────────────────────────────
const bill        = ref<Bill | null>(null)
const billLoading = ref(false)

async function loadBill(tableNo: number) {
  billLoading.value = true
  try {
    const { data } = await api.get<Bill>(`/cashier/bill/${restaurantId}/${tableNo}`)
    bill.value = data
  } catch {
    bill.value = null
  } finally {
    billLoading.value = false
  }
}

// ── Payment ───────────────────────────────────────────────────────────────────
const paymentMethods = [
  { value: 'cash', label: 'Cash', icon: '💵' },
  { value: 'card', label: 'Card', icon: '💳' },
  { value: 'upi',  label: 'UPI',  icon: '📱' },
]

const selectedPayment = ref<string | null>(null)
const paying          = ref(false)
const paymentDone     = ref(false)
const payError        = ref('')

async function processPayment() {
  if (!selectedTable.value || !selectedPayment.value) return
  paying.value   = true
  payError.value = ''
  try {
    await api.post('/cashier/payment', {
      table_no:       selectedTable.value.table_no,
      restaurant_id:  restaurantId,
      payment_method: selectedPayment.value,
    })
    paymentDone.value = true
    // Mark table as empty locally
    const t = tables.value.find((x) => x.id === selectedTable.value?.id)
    if (t) t.status = 'EMPTY'
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } } }
    payError.value = err?.response?.data?.detail ?? 'Payment failed.'
  } finally {
    paying.value = false
  }
}

// ── Feedback ─────────────────────────────────────────────────────────────────
const feedbackRating    = ref(0)
const feedbackComment   = ref('')
const feedbackSubmitting = ref(false)
const feedbackSubmitted  = ref(false)

async function submitFeedback() {
  if (!bill.value || feedbackSubmitted.value) return
  feedbackSubmitting.value = true
  try {
    await api.post('/cashier/feedback', {
      restaurant_id:  restaurantId,
      table_no:       bill.value.table_no,
      order_group_id: bill.value.order_group_id ?? null,
      rating:         feedbackRating.value || null,
      comment:        feedbackComment.value.trim() || null,
    })
    feedbackSubmitted.value = true
  } catch {
    // Feedback failure is non-critical — still allow receipt
    feedbackSubmitted.value = true
  } finally {
    feedbackSubmitting.value = false
  }
}

// ── Receipt ───────────────────────────────────────────────────────────────────
const showReceipt = ref(false)

function downloadReceipt() { showReceipt.value = true }

function printReceipt() {
  window.print()
}

function resetBilling() {
  selectedTable.value   = null
  bill.value            = null
  paymentDone.value     = false
  selectedPayment.value = null
  payError.value        = ''
  showReceipt.value     = false
  feedbackRating.value   = 0
  feedbackComment.value  = ''
  feedbackSubmitted.value = false
  loadTables()
}

onMounted(loadTables)
</script>