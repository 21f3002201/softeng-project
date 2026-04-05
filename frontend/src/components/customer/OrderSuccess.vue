<template>
  <div class="min-h-screen flex items-center justify-center bg-gray-50">
    <div class="bg-white rounded-2xl shadow-lg p-10 text-center">

      <h1 class="text-3xl font-semibold text-green-600 mb-4">
        Order Placed 🎉
      </h1>

      <p class="text-gray-600">
        Your order has been sent to the kitchen.
      </p>

      <p class="mt-4 text-sm text-gray-400">
        Order ID: {{ shortOrderId }}
      </p>
    
      <button
        type="button"
        class="mt-8 px-6 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition"
        @click="router.push(`/customer/menu?restaurantId=${restaurantId}&table=${tableNo}`)"
      >
        Back to Menu
      </button>


    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route  = useRoute()
const router = useRouter()

const shortOrderId = computed(() => {
  const id = route.query.orderGroupId as string | undefined
  if (!id) return '—'
  return id.split('-')[0].toUpperCase()
})

const restaurantId = computed(() => route.query.restaurantId as string)
const tableNo      = computed(() => route.query.table ?? '')
</script>