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
        <div class="bg-white rounded-lg border border-gray-200 p-4 shadow-sm hover:shadow-md transition">
          <div class="text-sm text-gray-500 font-medium">Pending Invoices</div>
          <div class="text-3xl font-bold text-green-600 mt-1">0</div>
        </div>
        <div class="bg-white rounded-lg border border-gray-200 p-4 shadow-sm hover:shadow-md transition">
          <div class="text-sm text-gray-500 font-medium">Today's Revenue</div>
          <div class="text-3xl font-bold text-blue-600 mt-1">₹0</div>
        </div>
        <div class="bg-white rounded-lg border border-gray-200 p-4 shadow-sm hover:shadow-md transition">
          <div class="text-sm text-gray-500 font-medium">Total Receivables</div>
          <div class="text-3xl font-bold text-orange-600 mt-1">₹0</div>
        </div>
        <div class="bg-white rounded-lg border border-gray-200 p-4 shadow-sm hover:shadow-md transition">
          <div class="text-sm text-gray-500 font-medium">Transactions</div>
          <div class="text-3xl font-bold text-purple-600 mt-1">0</div>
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
      </div>

      <!-- Tab Content -->
      <div class="bg-white rounded-lg border border-gray-200 shadow-sm p-6">
        <!-- Invoices Tab -->
        <div v-if="activeTab === 'invoices'">
          <h2 class="text-lg font-semibold text-gray-900 mb-4">Invoices</h2>
          <div class="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center text-gray-500">
            <p class="text-sm">No invoices to display</p>
          </div>
        </div>

        <!-- Accounts Receivable Tab -->
        <div v-if="activeTab === 'receivables'">
          <h2 class="text-lg font-semibold text-gray-900 mb-4">Accounts Receivable</h2>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
            <div class="bg-green-50 border border-green-200 rounded-lg p-4">
              <div class="text-sm text-green-700 font-medium">Paid Amount</div>
              <div class="text-2xl font-bold text-green-600 mt-1">₹0</div>
            </div>
            <div class="bg-red-50 border border-red-200 rounded-lg p-4">
              <div class="text-sm text-red-700 font-medium">Outstanding</div>
              <div class="text-2xl font-bold text-red-600 mt-1">₹0</div>
            </div>
          </div>
          <div class="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center text-gray-500">
            <p class="text-sm">No receivables data available</p>
          </div>
        </div>

        <!-- Report Tab -->
        <div v-if="activeTab === 'report'">
          <h2 class="text-lg font-semibold text-gray-900 mb-4">Daily Report</h2>
          <div class="space-y-3">
            <div class="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
              <span class="text-gray-700">Cash Collected</span>
              <span class="font-semibold text-gray-900">₹0</span>
            </div>
            <div class="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
              <span class="text-gray-700">Card Payments</span>
              <span class="font-semibold text-gray-900">₹0</span>
            </div>
            <div class="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
              <span class="text-gray-700">Digital Payments</span>
              <span class="font-semibold text-gray-900">₹0</span>
            </div>
            <div class="flex justify-between items-center p-3 border-t-2 border-gray-300 bg-blue-50 rounded-lg">
              <span class="text-gray-900 font-bold">Total</span>
              <span class="font-bold text-blue-600 text-lg">₹0</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Instructions -->
      <div class="mt-8 bg-blue-50 border border-blue-200 rounded-lg p-4">
        <p class="text-sm text-blue-900">
          <strong>Billing System:</strong> This system is for processing payments and managing invoices. Invoice data will be displayed here as orders are completed.
        </p>
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { logout } from '../../services/auth'

const router = useRouter()
const currentTime = ref('')
const activeTab = ref('invoices')

const tabs = [
  { id: 'invoices', label: 'Invoices' },
  { id: 'receivables', label: 'Accounts Receivable' },
  { id: 'report', label: 'Daily Report' }
]

onMounted(() => {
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

const handleLogout = async () => {
  await logout()
  router.push('/login')
}
</script>
