<template>
  <div class="p-8 bg-gray-50 min-h-screen">
    <div class="max-w-2xl mx-auto bg-white p-8 rounded-2xl shadow">
      <div class="flex items-center justify-between gap-3">
        <h2 class="text-2xl font-semibold">Cart Summary</h2>
        <button
          type="button"
          class="px-3 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50"
          @click="router.push(`/customer/menu?restaurantId=${restaurantId}&table=${tableNumber}`)"
        >
          Back to menu
        </button>
      </div>

      <div v-if="cartItems.length === 0" class="mt-6 text-sm text-gray-500 text-center py-10">
        Your cart is empty.
      </div>

      <div v-else class="mt-6 space-y-4">
        <!-- Cart Items -->
        <div
          v-for="item in cartItems"
          :key="item.id"
          class="flex items-center justify-between gap-4"
        >
          <div class="min-w-0">
            <div class="font-medium text-gray-900 truncate">{{ item.name }}</div>
            <div class="text-sm text-gray-600">₹{{ item.price }} each</div>
          </div>

          <div class="flex items-center gap-2">
            <button
              type="button"
              class="w-8 h-8 rounded-lg border border-gray-300 hover:bg-gray-50"
              @click="cart.setQty(item.id, item.qty - 1)"
            >−</button>
            <div class="w-10 text-center text-sm font-medium">{{ item.qty }}</div>
            <button
              type="button"
              class="w-8 h-8 rounded-lg border border-gray-300 hover:bg-gray-50"
              @click="cart.setQty(item.id, item.qty + 1)"
            >+</button>
          </div>

          <div class="text-right font-semibold">₹{{ item.price * item.qty }}</div>
        </div>

        <!-- Total -->
        <div class="border-t mt-6 pt-4 flex justify-between font-semibold">
          <span>Total</span>
          <span>₹{{ cart.total }}</span>
        </div>

        <!-- Phone number input -->
        <div class="mt-4">
          <label class="block text-sm font-medium text-gray-700 mb-1">Your Phone Number</label>
          <input
            v-model="customerPh"
            type="tel"
            maxlength="10"
            placeholder="Enter 10-digit mobile number"
            class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
            :class="phError ? 'border-red-400' : ''"
          />
          <p v-if="phError" class="text-red-500 text-xs mt-1">{{ phError }}</p>
        </div>

        <!-- Error -->
        <div v-if="orderError" class="bg-red-50 text-red-600 text-sm px-4 py-2 rounded-lg">
          {{ orderError }}
        </div>

        <!-- Place Order Button -->
        <button
          class="w-full mt-4 bg-indigo-600 text-white py-2 rounded-lg hover:bg-indigo-700 transition flex items-center justify-center gap-2 disabled:opacity-50"
          :disabled="loading"
          @click="handlePlaceOrder"
        >
          <span
            v-if="loading"
            class="animate-spin rounded-full h-4 w-4 border-2 border-white border-t-transparent"
          ></span>
          <span>{{ loading ? 'Placing Order...' : 'Place Order' }}</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useCart } from '../../stores/cart'
import type { CartItem } from '../../stores/cart'
import { placeOrder } from '../../api/orders'

const router = useRouter()
const route  = useRoute()
const cart   = useCart()

// ── Unwrap cart items ref ──────────────────────────────────────
const cartItems = computed(() => cart.items.value)

// ── Route params ───────────────────────────────────────────────
const restaurantId = computed(() => route.query.restaurantId as string)
const tableNumber  = computed(() => route.query.table ? Number(route.query.table) : null)

// ── State ──────────────────────────────────────────────────────
const customerPh = ref('')
const loading    = ref(false)
const orderError = ref<string | null>(null)
const phError    = ref<string | null>(null)

// ── Validation ─────────────────────────────────────────────────
const validatePhone = (): boolean => {
  if (!customerPh.value.trim()) {
    phError.value = 'Phone number is required.'
    return false
  }
  if (!/^\d{10}$/.test(customerPh.value)) {
    phError.value = 'Enter a valid 10-digit phone number.'
    return false
  }
  phError.value = null
  return true
}

// ── Place Order ────────────────────────────────────────────────
const handlePlaceOrder = async () => {
  if (!validatePhone()) return
  if (!restaurantId.value) {
    orderError.value = 'Restaurant not found. Please scan QR again.'
    return
  }

  loading.value    = true
  orderError.value = null

  try {
    const orderItems = cart.items.value.map((item: CartItem) => ({
      menu_id:  item.id,
      quantity: item.qty,
      ...(tableNumber.value && { table_no: tableNumber.value })
    }))

    const response = await placeOrder(
      restaurantId.value,
      customerPh.value,
      tableNumber.value,
      orderItems
    )

    cart.setOrderGroupId(response.data.order_group_id)  // ✅ save to store
    cart.clear()

    router.push(`/customer/order-success?orderGroupId=${response.data.order_group_id}&restaurantId=${restaurantId.value}&table=${tableNumber.value ?? ''}`)

  } catch (err: any) {
    orderError.value = err.response?.data?.detail || 'Failed to place order. Please try again.'
  } finally {
    loading.value = false
  }
}
</script>