<template>
  <div class="min-h-screen bg-gradient-to-br from-orange-50 via-white to-red-50">
    <!-- Header -->
    <div class="bg-white border-b border-gray-200 shadow-sm">
      <div class="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 bg-orange-600 rounded-lg flex items-center justify-center">
            <span class="text-white font-bold text-lg">🍳</span>
          </div>
          <div>
            <h1 class="text-2xl font-bold text-gray-900">Kitchen Display System</h1>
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
          <div class="text-sm text-gray-500 font-medium">Pending Orders</div>
          <div class="text-3xl font-bold text-orange-600 mt-1">0</div>
        </div>
        <div class="bg-white rounded-lg border border-gray-200 p-4 shadow-sm hover:shadow-md transition">
          <div class="text-sm text-gray-500 font-medium">In Progress</div>
          <div class="text-3xl font-bold text-blue-600 mt-1">0</div>
        </div>
        <div class="bg-white rounded-lg border border-gray-200 p-4 shadow-sm hover:shadow-md transition">
          <div class="text-sm text-gray-500 font-medium">Ready to Serve</div>
          <div class="text-3xl font-bold text-green-600 mt-1">0</div>
        </div>
        <div class="bg-white rounded-lg border border-gray-200 p-4 shadow-sm hover:shadow-md transition">
          <div class="text-sm text-gray-500 font-medium">Average Time</div>
          <div class="text-3xl font-bold text-purple-600 mt-1">-- min</div>
        </div>
      </div>

      <!-- Order Display -->
      <div class="bg-white rounded-lg border border-gray-200 shadow-sm p-6">
        <h2 class="text-lg font-semibold text-gray-900 mb-4">Active Orders</h2>
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div class="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center text-gray-500">
            <p class="text-sm">No active orders at the moment</p>
          </div>
        </div>
      </div>

      <!-- Instructions -->
      <div class="mt-8 bg-blue-50 border border-blue-200 rounded-lg p-4">
        <p class="text-sm text-blue-900">
          <strong>Kitchen Display System:</strong> This system displays orders from the restaurant. Orders will appear here as they are placed by customers and managers.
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
