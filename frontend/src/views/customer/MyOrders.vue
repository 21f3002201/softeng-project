<template>
  <div class="min-h-screen bg-gray-50 p-6">
    <div class="max-w-2xl mx-auto space-y-6">

      <!-- Header -->
      <div class="flex items-center justify-between">
        <h1 class="text-2xl font-semibold text-gray-900">My Order</h1>
        <button
          type="button"
          class="px-3 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50"
          @click="router.push(`/customer/menu?restaurantId=${restaurantId}&table=${tableNo}`)"
        >
          Back to Menu
        </button>
      </div>

      <!-- Loading -->
      <div v-if="loading" class="flex justify-center items-center h-48">
        <div class="animate-spin rounded-full h-10 w-10 border-4 border-indigo-400 border-t-transparent"></div>
      </div>

      <!-- Error -->
      <div v-else-if="error" class="bg-red-50 text-red-600 px-4 py-3 rounded-xl text-sm">
        {{ error }}
      </div>

      <!-- Order Summary -->
      <div v-else-if="order" class="bg-white rounded-2xl border border-gray-200 overflow-hidden">

        <!-- Order Header -->
        <div class="px-6 py-4 border-b border-gray-100 bg-indigo-50">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-xs text-gray-500">Order ID</p>
              <p class="text-sm font-semibold text-gray-800 font-mono">{{ shortOrderId }}</p>
            </div>
            <!-- ✅ Dynamic status badge -->
            <span
              class="px-3 py-1 rounded-full text-xs font-medium"
              :class="{
                'bg-yellow-100 text-yellow-700': order.status === 'Placed — will be delivered soon 🍽️',
                'bg-green-100 text-green-700':   order.status === 'done',
                'bg-red-100 text-red-700':       order.status === 'cancelled',
              }"
            >
              {{ order.status }}
            </span>
          </div>
          <div class="mt-3 flex gap-6 text-xs text-gray-500">
            <span v-if="order.table_no">Table: <span class="font-medium text-gray-700">{{ order.table_no }}</span></span>
            <span>Phone: <span class="font-medium text-gray-700">{{ order.customer_ph }}</span></span>
            <span>Time: <span class="font-medium text-gray-700">{{ formattedTime }}</span></span>
          </div>
        </div>

        <!-- Items -->
        <div class="px-6 py-4 space-y-4">
          <h2 class="text-sm font-semibold text-gray-700">Items Ordered</h2>

          <div
            v-for="item in order.items"
            :key="item.menu_id"
            class="flex items-center justify-between gap-4"
          >
            <div class="min-w-0">
              <p class="text-sm font-medium text-gray-900 truncate">{{ item.name }}</p>
              <p class="text-xs text-gray-400">₹{{ item.price }} × {{ item.quantity }}</p>
            </div>
            <p class="text-sm font-semibold text-gray-800 shrink-0">₹{{ item.subtotal }}</p>
          </div>
        </div>

        <!-- Total -->
        <div class="px-6 py-4 border-t border-gray-100 flex justify-between items-center">
          <span class="text-sm font-semibold text-gray-700">Total</span>
          <span class="text-lg font-bold text-indigo-600">₹{{ order.total }}</span>
        </div>

        <!-- Cancel Order Button — only show if status is pending -->
        <div v-if="isCancellable" class="px-6 py-4 border-t border-gray-100">

          <!-- Cancel error -->
          <div v-if="cancelError" class="mb-3 bg-red-50 text-red-600 text-sm px-4 py-2 rounded-lg">
            {{ cancelError }}
          </div>

          <!-- Cancelled success -->
          <div v-if="cancelSuccess" class="mb-3 bg-green-50 text-green-600 text-sm px-4 py-2 rounded-lg">
            Order cancelled successfully.
          </div>

          <button
            type="button"
            class="w-full py-2 rounded-lg border border-red-400 text-red-500 text-sm font-medium hover:bg-red-50 transition flex items-center justify-center gap-2 disabled:opacity-50"
            :disabled="cancelling"
            @click="handleCancel"
          >
            <span
              v-if="cancelling"
              class="animate-spin rounded-full h-4 w-4 border-2 border-red-400 border-t-transparent"
            ></span>
            <span>{{ cancelling ? 'Cancelling...' : 'Cancel Order' }}</span>
          </button>
        </div>

      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getOrderSummary, cancelOrder } from '../../api/orders'

const route  = useRoute()
const router = useRouter()

// ── Route params ───────────────────────────────────────────────
const orderGroupId = computed(() => route.query.orderGroupId as string)
const restaurantId = computed(() => route.query.restaurantId as string)
const tableNo      = computed(() => route.query.table ?? '')

// ── State ──────────────────────────────────────────────────────
const order         = ref<any>(null)
const loading       = ref(false)
const error         = ref<string | null>(null)
const cancelling    = ref(false)
const cancelError   = ref<string | null>(null)
const cancelSuccess = ref(false)

// ── Helpers ────────────────────────────────────────────────────
const shortOrderId = computed(() => {
  if (!orderGroupId.value) return '—'
  return orderGroupId.value.split('-')[0].toUpperCase()
})

const formattedTime = computed(() => {
  if (!order.value?.created_at) return '—'
  return new Date(order.value.created_at).toLocaleTimeString('en-IN', {
    hour: '2-digit', minute: '2-digit'
  })
})

// ✅ Show cancel button only if status is pending (not done or already cancelled)
const isCancellable = computed(() => {
  if (!order.value) return false
  const status = order.value.raw_status  // raw status from DB
  return status === 'pending'
})

// ── Fetch order summary ────────────────────────────────────────
const fetchOrder = async () => {
  if (!orderGroupId.value) {
    error.value = 'Order not found.'
    return
  }
  loading.value = true
  error.value   = null
  try {
    const response = await getOrderSummary(orderGroupId.value)
    order.value   = response.data
  } catch (err: any) {
    error.value = err.response?.data?.detail || 'Failed to load order.'
  } finally {
    loading.value = false
  }
}

// ── Cancel order ───────────────────────────────────────────────
const handleCancel = async () => {
  if (!order.value?.customer_ph) return
  cancelling.value  = true
  cancelError.value = null
  try {
    await cancelOrder(orderGroupId.value, order.value.customer_ph)
    cancelSuccess.value  = true
    order.value.raw_status = 'cancelled'  // update UI immediately
    order.value.status     = 'cancelled'
  } catch (err: any) {
    cancelError.value = err.response?.data?.detail || 'Failed to cancel order.'
  } finally {
    cancelling.value = false
  }
}

onMounted(fetchOrder)
</script>