<template>
  <div class="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-purple-50 flex items-center justify-center px-4">
    <div class="w-full max-w-sm space-y-6">

      <div class="text-center space-y-2">
        <div class="text-5xl">🍽️</div>
        <h1 class="text-2xl font-bold text-gray-900">RestroOps</h1>
        <p class="text-sm text-gray-500">Takeaway Self-Ordering</p>
      </div>

      <div v-if="step === 'scan'" class="bg-white rounded-2xl border border-gray-200 shadow-sm p-6 space-y-4">
        <h2 class="text-base font-semibold text-gray-900">Enter Restaurant ID</h2>
        <p class="text-xs text-gray-500">Scan the QR code at the counter or enter the restaurant ID manually.</p>

        <div class="overflow-hidden rounded-xl border-2 border-dashed border-indigo-200 bg-indigo-50">
          <div id="qr-reader" class="w-full"></div>
          
          <div v-if="!isScanning" class="p-8 text-center space-y-3">
            <div class="text-4xl">📷</div>
            <button 
              @click="startScanner" 
              class="text-sm font-medium text-indigo-600 hover:text-indigo-800 transition underline"
            >
              Open Camera Scanner
            </button>
          </div>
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

        <button @click="resetToScan" class="w-full py-2 text-xs text-gray-400 hover:text-gray-600">
          ← Change Restaurant
        </button>
      </div>

    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { api } from '../../composables/useApi'
import { Html5QrcodeScanner } from "html5-qrcode"

const router = useRouter()
const route  = useRoute()

type RestaurantInfo = { id: string; name: string; city: string; address: string }

// State
const step              = ref<'scan' | 'phone'>('scan')
const restaurantIdInput = ref('')
const restaurant        = ref<RestaurantInfo | null>(null)
const customerPhone     = ref('')
const scanLoading       = ref(false)
const scanError         = ref('')
const phoneError        = ref('')

// Scanner Logic
const isScanning = ref(false)
let html5QrcodeScanner: Html5QrcodeScanner | null = null

const startScanner = async () => {
  isScanning.value = true
  // Wait for the DOM element #qr-reader to be available
  await nextTick()
  
  html5QrcodeScanner = new Html5QrcodeScanner(
    "qr-reader",
    { 
      fps: 10, 
      qrbox: { width: 250, height: 250 },
      aspectRatio: 1.0
    },
    /* verbose= */ false
  )
  
  html5QrcodeScanner.render(onScanSuccess, (err) => {
    // Silently ignore scan failures (common when no QR is in frame)
  })
}

function onScanSuccess(decodedText: string) {
  restaurantIdInput.value = decodedText
  stopScanner()
  loadRestaurant() // Auto-load once scanned
}

const stopScanner = () => {
  if (html5QrcodeScanner) {
    html5QrcodeScanner.clear().catch(error => {
      console.error("Failed to clear scanner:", error)
    })
    html5QrcodeScanner = null
  }
  isScanning.value = false
}

const resetToScan = () => {
  step.value = 'scan'
  // Optional: automatically restart scanner when going back
}

// Data Fetching
onMounted(() => {
  const rid = route.query.rid as string
  if (rid) {
    restaurantIdInput.value = rid
    loadRestaurant()
  }
})

onUnmounted(() => {
  stopScanner()
})

async function loadRestaurant() {
  const id = restaurantIdInput.value.trim()
  if (!id) { scanError.value = 'Please enter a restaurant ID.'; return }

  scanError.value  = ''
  scanLoading.value = true
  try {
    const { data } = await api.get<RestaurantInfo>(`/customer/restaurant/${id}`)
    restaurant.value = data
    stopScanner() // Ensure camera is off if it was on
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

<style>
/* Styling the html5-qrcode library buttons and UI */
#qr-reader {
  border: none !important;
}
#qr-reader__dashboard_section_csr button {
  @apply mt-2 px-4 py-2 bg-indigo-600 text-white rounded-lg text-xs font-semibold hover:bg-indigo-700 transition;
}
#qr-reader__status_span {
  @apply text-xs font-medium text-gray-500 !important;
}
video {
  @apply rounded-lg !important;
}
</style>