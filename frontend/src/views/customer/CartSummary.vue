<template>
  <div class="p-8 bg-gray-50 min-h-screen">
    <div class="max-w-2xl mx-auto bg-white p-8 rounded-2xl shadow">
      <div class="flex items-center justify-between gap-3">
        <h2 class="text-2xl font-semibold">Order Summary</h2>
        <button
          type="button"
          class="px-3 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50"
          @click="router.push('/customer/menu')"
        >
          Back to menu
        </button>
      </div>

      <div v-if="items.length === 0" class="mt-6 text-sm text-gray-500 text-center py-10">
        Your cart is empty.
      </div>

      <div v-else class="mt-6 space-y-4">
        <div v-for="item in items" :key="item.id" class="flex items-center justify-between gap-4">
          <div class="min-w-0">
            <div class="font-medium text-gray-900 truncate">{{ item.name }}</div>
            <div class="text-sm text-gray-600">₹{{ item.price }} each</div>
          </div>

          <div class="flex items-center gap-2">
            <button
              type="button"
              class="w-8 h-8 rounded-lg border border-gray-300 hover:bg-gray-50"
              @click="cart.setQty(item.id, item.qty - 1)"
            >
              -
            </button>
            <div class="w-10 text-center text-sm font-medium">{{ item.qty }}</div>
            <button
              type="button"
              class="w-8 h-8 rounded-lg border border-gray-300 hover:bg-gray-50"
              @click="cart.setQty(item.id, item.qty + 1)"
            >
              +
            </button>
          </div>

          <div class="text-right font-semibold">₹{{ item.price * item.qty }}</div>
        </div>

        <div class="border-t mt-6 pt-4 flex justify-between font-semibold">
          <span>Total</span>
          <span>₹{{ total }}</span>
        </div>

        <button
          class="w-full mt-4 bg-indigo-600 text-white py-2 rounded-lg hover:bg-indigo-700 transition"
          @click="placeOrder"
        >
          Place Order
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from "vue"
import { useRouter } from "vue-router"
import { useCart } from "../../stores/cart"

const router = useRouter()
const cart = useCart()
const items = computed(() => cart.items.value)
const total = computed(() => cart.total.value)

function placeOrder() {
  cart.clear()
  router.push("/customer/order-success")
}
</script>