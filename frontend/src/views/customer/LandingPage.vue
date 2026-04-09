<template>
  <div class="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-purple-50 flex items-center justify-center px-4">
    <div class="w-full max-w-sm space-y-6">

      <!-- Header -->
      <div class="text-center space-y-2">
        <div class="text-5xl">🍽️</div>
        <h1 class="text-2xl font-bold text-gray-900">RestroOps</h1>
        <p class="text-sm text-gray-500">Takeaway Self-Ordering</p>
      </div>

      <!-- Step 1: Enter restaurant ID or scan QR -->
      <div v-if="step === 'scan'" class="bg-white rounded-2xl border border-gray-200 shadow-sm p-6 space-y-4">
        <h2 class="text-base font-semibold text-gray-900">Enter Restaurant ID</h2>
        <p class="text-xs text-gray-500">Scan the QR code at the counter or enter the restaurant ID manually.</p>

        <!-- Simulated QR area -->
        <div class="rounded-xl border-2 border-dashed border-indigo-200 bg-indigo-50 p-6 text-center space-y-2">
          <div class="text-4xl">📷</div>
          <p class="text-xs text-gray-500">QR scanning coming soon</p>
        </div>

        <div class="relative flex items-center gap-2">
          <div class="flex-grow border-t border-gray-200"></div>
          <span class="text-xs text-gray-400">or enter manually</span>
          <div class="flex-grow border-t border-gray-200"></div>
        </div>

        <div>
          <label class="block text-xs font-medium text-gray-600 mb-1">Restaurant ID (UUID)</label>
          <input v-model="restaurantIdInput" type="text"
            placeholder="e.g. 3fa85f64-5717-4562-b3fc-2c963f66afa6"
            class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200 font-mono" />
        </div>

        <p v-if="scanError" class="text-red-500 text-xs">{{ scanError }}</p>

        <button @click="loadRestaurant" :disabled="scanLoading"
          class="w-full py-2.5 rounded-xl bg-indigo-600 text-white font-semibold text-sm hover:bg-indigo-700 disabled:opacity-60 transition">
          {{ scanLoading ? 'Loading…' : 'Continue' }}
        </button>

        <button @click="$router.push('/login')"
          class="w-full py-2 text-xs text-gray-400 hover:text-gray-600">
          ← Back to Staff Login
        </button>
      </div>

      <!-- Step 2: Phone number -->
      <div v-else-if="step === 'phone'" class="bg-white rounded-2xl border border-gray-200 shadow-sm p-6 space-y-4">
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 rounded-xl bg-indigo-50 flex items-center justify-center text-xl">🏪</div>
          <div>
            <h2 class="text-base font-semibold text-gray-900">{{ restaurant?.name }}</h2>
            <p class="text-xs text-gray-500">{{ restaurant?.city }}</p>
          </div>
        </div>

        <div>
          <label class="block text-xs font-medium text-gray-600 mb-1">Your Phone Number</label>
          <input v-model="customerPhone" type="tel"
            placeholder="e.g. 9876543210"
            class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200" />
          <p class="text-xs text-gray-400 mt-1">Used to track your order status</p>
        </div>

        <p v-if="phoneError" class="text-red-500 text-xs">{{ phoneError }}</p>

        <button @click="proceedToMenu"
          class="w-full py-2.5 rounded-xl bg-indigo-600 text-white font-semibold text-sm hover:bg-indigo-700 transition">
          Browse Menu
        </button>

        <button @click="step = 'scan'" class="w-full py-2 text-xs text-gray-400 hover:text-gray-600">
          ← Change Restaurant
        </button>
      </div>

    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { api } from '../../composables/useApi'

const router = useRouter()
const route  = useRoute()

type RestaurantInfo = { id: string; name: string; city: string; address: string }

const step              = ref<'scan' | 'phone'>('scan')
const restaurantIdInput = ref('')
const restaurant        = ref<RestaurantInfo | null>(null)
const customerPhone     = ref('')
const scanLoading       = ref(false)
const scanError         = ref('')
const phoneError        = ref('')

// Auto-fill from URL param ?rid=UUID (QR code would encode this URL)
onMounted(() => {
  const rid = route.query.rid as string
  if (rid) {
    restaurantIdInput.value = rid
    loadRestaurant()
  }
})

async function loadRestaurant() {
  const id = restaurantIdInput.value.trim()
  if (!id) { scanError.value = 'Please enter a restaurant ID.'; return }

  scanError.value  = ''
  scanLoading.value = true
  try {
    const { data } = await api.get<RestaurantInfo>(`/customer/restaurant/${id}`)
    restaurant.value = data
    step.value = 'phone'
  } catch {
    scanError.value = 'Restaurant not found. Please check the ID.'
  } finally {
    scanLoading.value = false
  }
}

function proceedToMenu() {
  if (!customerPhone.value.trim()) {
    phoneError.value = 'Please enter your phone number.'
    return
  }
  if (!/^\d{10}$/.test(customerPhone.value.trim())) {
    phoneError.value = 'Please enter a valid 10-digit phone number.'
    return
  }
  phoneError.value = ''

  // Navigate to ordering page with state
  router.push({
    name: 'customer-order',
    query: {
      rid:   restaurant.value!.id,
      phone: customerPhone.value.trim(),
      name:  restaurant.value!.name,
    },
  })
}
</script>