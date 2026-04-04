<template>
  <div class="min-h-screen bg-gradient-to-br from-green-50 via-white to-blue-50">
    <!-- Header -->
    <div class="bg-white border-b border-gray-200 shadow-sm">
      <div class="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 bg-green-600 rounded-lg flex items-center justify-center">
            <span class="text-white font-bold text-lg">💳</span>
          </div>
          <div>
            <h1 class="text-2xl font-bold text-gray-900">Billing System</h1>
            <p class="text-sm text-gray-500">{{ currentTime }}</p>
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
          <div class="text-sm text-gray-500 font-medium">Pending Invoices</div>
          <div class="text-3xl font-bold text-green-600 mt-1">{{ pendingInvoicesCount }}</div>
        </div>
        <div class="bg-white rounded-lg border border-gray-200 p-4 shadow-sm">
          <div class="text-sm text-gray-500 font-medium">Total Receivables</div>
          <div class="text-3xl font-bold text-blue-600 mt-1">₹{{ receivables.total_receivable.toFixed(0) }}</div>
        </div>
        <div class="bg-white rounded-lg border border-gray-200 p-4 shadow-sm">
          <div class="text-sm text-gray-500 font-medium">Paid Today</div>
          <div class="text-3xl font-bold text-orange-600 mt-1">{{ paidInvoicesCount }}</div>
        </div>
        <div class="bg-white rounded-lg border border-gray-200 p-4 shadow-sm">
          <div class="text-sm text-gray-500 font-medium">Pending Payments</div>
          <div class="text-3xl font-bold text-purple-600 mt-1">{{ receivables.pending_payments }}</div>
        </div>
      </div>

      <!-- Tabs -->
      <div class="flex gap-2 mb-6 border-b border-gray-200">
        <button
          v-for="tab in tabs"
          :key="tab.id"
          @click="activeTab = tab.id"
          :class="[
            'px-4 py-3 font-medium text-sm border-b-2 transition',
            activeTab === tab.id
              ? 'border-green-600 text-green-600'
              : 'border-transparent text-gray-600 hover:text-gray-900'
          ]"
        >
          {{ tab.label }}
        </button>
        <button @click="loadData" class="ml-auto px-4 py-2 rounded bg-gray-200 text-sm font-medium hover:bg-gray-300">
          Refresh
        </button>
      </div>

      <!-- Tab Content -->
      <div class="bg-white rounded-lg border border-gray-200 shadow-sm p-6">
        <!-- Invoices Tab -->
        <div v-if="activeTab === 'invoices'">
          <h2 class="text-lg font-semibold text-gray-900 mb-4">Pending Invoices</h2>
          <div v-if="loading" class="text-center py-8 text-gray-500">Loading invoices...</div>
          <div v-else-if="invoices.length === 0" class="text-center py-8 text-gray-500">
            <p>No invoices to display</p>
          </div>
          <div v-else class="overflow-x-auto">
            <table class="w-full text-sm">
              <thead class="bg-gray-50 border-b">
                <tr>
                  <th class="px-4 py-3 text-left font-semibold">Table</th>
                  <th class="px-4 py-3 text-left font-semibold">Amount</th>
                  <th class="px-4 py-3 text-left font-semibold">Status</th>
                  <th class="px-4 py-3 text-left font-semibold">Requested At</th>
                  <th class="px-4 py-3 text-left font-semibold">Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="invoice in invoices" :key="invoice.invoice_id" class="border-b hover:bg-gray-50">
                  <td class="px-4 py-3">{{ invoice.table_no }}</td>
                  <td class="px-4 py-3 font-semibold">₹{{ invoice.amount.toFixed(2) }}</td>
                  <td class="px-4 py-3">
                    <span :class="[
                      'px-2 py-1 rounded text-xs font-semibold',
                      invoice.status === 'paid' ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'
                    ]">
                      {{ invoice.status }}
                    </span>
                  </td>
                  <td class="px-4 py-3 text-xs text-gray-600">{{ formatTime(invoice.payment_requested_at) }}</td>
                  <td class="px-4 py-3">
                    <button
                      v-if="invoice.status !== 'paid'"
                      @click="handleNotifyPayment(invoice.order_id)"
                      class="px-2 py-1 text-xs bg-blue-600 text-white rounded hover:bg-blue-700"
                    >
                      Notify
                    </button>
                    <button
                      v-if="invoice.status === 'ready_for_payment'"
                      @click="handleCompletePayment(invoice.order_id)"
                      class="px-2 py-1 text-xs bg-green-600 text-white rounded hover:bg-green-700"
                    >
                      Complete
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <!-- Accounts Receivable Tab -->
        <div v-if="activeTab === 'receivables'">
          <h2 class="text-lg font-semibold text-gray-900 mb-4">Accounts Receivable</h2>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
            <div class="bg-red-50 border border-red-200 rounded-lg p-4">
              <div class="text-sm text-red-700 font-medium">Outstanding</div>
              <div class="text-2xl font-bold text-red-600 mt-1">₹{{ receivables.total_receivable.toFixed(2) }}</div>
            </div>
            <div class="bg-orange-50 border border-orange-200 rounded-lg p-4">
              <div class="text-sm text-orange-700 font-medium">Pending Payments</div>
              <div class="text-2xl font-bold text-orange-600 mt-1">{{ receivables.pending_payments }}</div>
            </div>
          </div>
          <div class="p-4 bg-blue-50 border border-blue-200 rounded text-sm text-blue-900">
            <p>Total amount pending from orders that are ready for payment or already served.</p>
          </div>
        </div>

        <!-- Report Tab -->
        <div v-if="activeTab === 'report'">
          <h2 class="text-lg font-semibold text-gray-900 mb-4">Invoice Summary</h2>
          <div class="space-y-3">
            <div class="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
              <span class="text-gray-700 font-medium">Total Invoices</span>
              <span class="font-semibold text-gray-900">{{ invoices.length }}</span>
            </div>
            <div class="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
              <span class="text-gray-700 font-medium">Paid Invoices</span>
              <span class="font-semibold text-green-600">{{ paidInvoicesCount }}</span>
            </div>
            <div class="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
              <span class="text-gray-700 font-medium">Pending Invoices</span>
              <span class="font-semibold text-orange-600">{{ pendingInvoicesCount }}</span>
            </div>
            <div class="flex justify-between items-center p-3 border-t-2 border-gray-300 bg-blue-50 rounded-lg">
              <span class="text-gray-900 font-bold">Total Amount Receivable</span>
              <span class="font-bold text-blue-600 text-lg">₹{{ receivables.total_receivable.toFixed(2) }}</span>
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, onMounted } from 'vue'
import { useAuthStore } from '../../stores/auth'
import { api } from '../../composables/useApi'

type Invoice = {
  invoice_id: string
  order_id: string
  restaurant_id: string
  table_no: number
  amount: number
  status: string
  payment_requested_at?: string | null
  paid_at?: string | null
}

type ReceivablesResponse = {
  total_receivable: number
  pending_payments: number
}

type InvoicesResponse = {
  invoices: Invoice[]
  count: number
}

const auth = useAuthStore()
const restaurantId = localStorage.getItem('restaurant_id')
const invoices = ref<Invoice[]>([])
const receivables = ref<ReceivablesResponse>({ total_receivable: 0, pending_payments: 0 })
const loading = ref(false)
const currentTime = ref('')
const activeTab = ref('invoices')
const paidInvoicesCount = computed(() => invoices.value.filter((i) => i.status === 'paid').length)
const pendingInvoicesCount = computed(() => invoices.value.filter((i) => i.status !== 'paid').length)

const tabs = [
  { id: 'invoices', label: 'Invoices' },
  { id: 'receivables', label: 'Accounts Receivable' },
  { id: 'report', label: 'Daily Report' }
]

function formatTime(dateStr: string | null | undefined) {
  if (!dateStr) return 'N/A'
  try {
    return new Date(dateStr).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })
  } catch {
    return 'N/A'
  }
}

async function loadData() {
  loading.value = true
  try {
    const [{ data: invoiceRes }, { data: receivablesRes }] = await Promise.all([
      api.get<InvoicesResponse>('/billing/invoices', {
        params: { restaurant_id: restaurantId ?? undefined },
      }),
      api.get<ReceivablesResponse>('/billing/accountsreceivable', {
        params: { restaurant_id: restaurantId ?? undefined },
      }),
    ])
    invoices.value = invoiceRes.invoices
    receivables.value = receivablesRes
  } catch (err) {
    console.error('Failed to load data:', err)
  } finally {
    loading.value = false
  }
}

async function handleNotifyPayment(orderId: string) {
  try {
    await api.post(`/billing/notify-payment/${orderId}`)
    await loadData()
  } catch (err) {
    console.error('Failed to notify payment:', err)
  }
}

async function handleCompletePayment(orderId: string) {
  try {
    await api.post(`/billing/payments/${orderId}/complete`)
    await loadData()
  } catch (err) {
    console.error('Failed to complete payment:', err)
  }
}

const handleLogout = async () => {
  await auth.logout()
}

onMounted(() => {
  loadData()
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
