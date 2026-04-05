<template>
  <div class="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-purple-50 text-gray-800">
    <main class="px-6 py-6 max-w-7xl mx-auto space-y-6">

      <!-- Header -->
      <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h1 class="text-2xl font-semibold text-gray-900">Menu</h1>
          <p v-if="tableNumber" class="text-sm text-gray-600">Table: {{ tableNumber }}</p>
        </div>
        
        <div class="flex items-center gap-2">
         <button
      v-if="cart.orderGroupId.value"
      type="button"
      class="px-4 py-2 rounded-lg border border-indigo-600 text-indigo-600 text-sm font-medium hover:bg-indigo-50 transition"
      @click="router.push(`/customer/my-orders?orderGroupId=${cart.orderGroupId.value}&restaurantId=${restaurantId}&table=${tableNumber ?? ''}`)"
    >
      My Order
    </button>

        <button
          type="button"
          class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition"
          @click="router.push(`/customer/cart?restaurantId=${restaurantId}&table=${tableNumber ?? ''}`)"
        >
          View Cart ({{ cart.count }})
        </button>
      </div>
       </div>

      

      <!-- Loading -->
      <div v-if="loading" class="flex justify-center items-center h-64">
        <div class="animate-spin rounded-full h-10 w-10 border-4 border-indigo-400 border-t-transparent"></div>
      </div>

      <!-- Error -->
      <div v-else-if="error" class="bg-red-50 text-red-600 px-4 py-3 rounded-xl text-sm">
        {{ error }}
      </div>

      <!-- Menu -->
      <section v-else class="bg-white rounded-2xl border border-gray-200">

        <!-- Filters -->
        <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 px-5 py-4 border-b border-gray-200">
          <div>
            <h2 class="text-base font-semibold text-gray-900">Menu</h2>
            <p class="text-sm text-gray-500">{{ filteredDishes.length }} item(s) available</p>
          </div>

          <input
            v-model="menuQuery"
            type="search"
            placeholder="Search dishes..."
            class="w-full sm:w-56 px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
          />
        </div>

        <!-- Dishes Grid -->
        <div class="p-5">
          <div class="grid gap-4 [grid-template-columns:repeat(auto-fit,minmax(220px,1fr))]">

            <div
              v-for="dish in filteredDishes"
              :key="dish.id"
              class="rounded-2xl border border-gray-200 bg-white overflow-hidden transition hover:border-indigo-200 hover:shadow-sm"
            >
              <!-- Image -->
              <div class="h-36 bg-gray-100 overflow-hidden">
                <img
                  v-if="dish.image_base64"
                  :src="`data:image/jpeg;base64,${dish.image_base64}`"
                  :alt="dish.name"
                  class="w-full h-full object-cover"
                />
                <div v-else class="w-full h-full flex items-center justify-center text-4xl text-gray-300">
                  🍽️
                </div>
              </div>

              <!-- Info -->
              <div class="p-4">
                <div class="text-sm font-semibold text-gray-900 truncate">{{ dish.name }}</div>
                <div class="text-xs text-gray-400 mt-1 line-clamp-2">{{ dish.description }}</div>
                <div class="mt-2 text-sm font-semibold text-gray-900">₹{{ dish.price }}</div>

                <button
                  type="button"
                  class="mt-3 w-full px-3 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition"
                  @click="cart.addItem({ id: dish.id, name: dish.name, price: dish.price })"
                >
                  Add to Cart
                </button>
              </div>
            </div>

            <div v-if="filteredDishes.length === 0" class="col-span-full text-center text-sm text-gray-500 py-10">
              No dishes found.
            </div>
          </div>
        </div>
      </section>

    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useCart } from '../../stores/cart'
import { getMenu } from '../../api/menu'

type Dish = {
  id: string
  name: string
  description: string
  price: number
  image_base64: string
  is_available: boolean
  restaurant_id: string
}

const route  = useRoute()
const router = useRouter()
const cart   = useCart()

// ── Route params ───────────────────────────────────────────────
const restaurantId = computed(() => route.query.restaurantId as string)
const tableNumber  = computed(() => route.query.table)                 

// ── State ──────────────────────────────────────────────────────
const dishes    = ref<Dish[]>([])
const menuQuery = ref('')
const loading   = ref(false)
const error     = ref<string | null>(null)

// ── Fetch menu from API ────────────────────────────────────────
const fetchMenu = async () => {
  if (!restaurantId.value) {
    error.value = 'Restaurant not found.'
    return
  }
  loading.value = true
  error.value   = null
  try {
    const response = await getMenu(restaurantId.value)
    dishes.value   = response.data
  } catch (err: any) {
    error.value = err.response?.data?.detail || 'Failed to load menu. Please try again.'
  } finally {
    loading.value = false
  }
}

// ── Search filter ──────────────────────────────────────────────
const filteredDishes = computed(() => {
  const q = menuQuery.value.trim().toLowerCase()
  return dishes.value.filter(d =>
    q ? d.name.toLowerCase().includes(q) || d.description?.toLowerCase().includes(q) : true
  )
})

onMounted(fetchMenu)
</script>