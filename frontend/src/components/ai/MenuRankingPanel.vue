<template>
  <div class="space-y-6">
    <div class="bg-white rounded-2xl border border-gray-200 p-6">
      <div class="flex items-center justify-between mb-6">
        <div>
          <h2 class="text-2xl font-bold text-gray-900">AI Menu Ranking Engine</h2>
          <p class="text-sm text-gray-500 mt-1">Optimize menu ranking using restaurant & customer data</p>
        </div>
        <button
          @click="loadRanking"
          :disabled="loading"
          class="px-6 py-2 bg-indigo-600 text-white rounded-lg font-medium hover:bg-indigo-700 transition disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {{ loading ? 'Loading...' : 'Generate Ranking' }}
        </button>
      </div>

      <div v-if="error" class="mb-6 p-4 bg-red-50 border border-red-200 text-red-700 rounded-lg">
        {{ error }}
      </div>

      <!-- 3-Lane Layout -->
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <!-- Lane 1: Restaurant Side -->
        <div class="bg-blue-50 rounded-xl border-2 border-blue-200 overflow-hidden">
          <div class="bg-blue-600 text-white px-4 py-3 font-semibold">
            🏪 Restaurant Score (60% weight)
          </div>
          <div class="p-4">
            <div class="space-y-2 text-sm mb-4">
              <div class="flex items-center gap-2"><span>📊</span> <span>Profitability</span></div>
              <div class="flex items-center gap-2"><span>📦</span> <span>Inventory Status</span></div>
              <div class="flex items-center gap-2"><span>🌤️</span> <span>Weather</span></div>
              <div class="flex items-center gap-2"><span>⏰</span> <span>Time</span></div>
              <div class="flex items-center gap-2"><span>🎄</span> <span>Season</span></div>
              <div class="flex items-center gap-2"><span>🎉</span> <span>Festivals</span></div>
            </div>

            <div v-if="restaurantScores" class="mt-4 space-y-2">
              <div
                v-for="(score, itemId) in restaurantScores"
                :key="`r-${itemId}`"
                class="flex items-center justify-between bg-white p-2 rounded border border-blue-100"
              >
                <span class="text-xs font-medium text-gray-700">{{ itemId }}</span>
                <span class="text-sm font-bold text-blue-600">{{ score.toFixed(1) }}</span>
              </div>
            </div>
            <div v-else class="text-center text-gray-400 text-sm py-8">
              Click "Generate Ranking" to see scores
            </div>
          </div>
        </div>

        <!-- Lane 2: Customer Side -->
        <div class="bg-purple-50 rounded-xl border-2 border-purple-200 overflow-hidden">
          <div class="bg-purple-600 text-white px-4 py-3 font-semibold">
            👤 Customer Score (40% weight)
          </div>
          <div class="p-4">
            <div class="space-y-2 text-sm mb-4">
              <div class="flex items-center gap-2"><span>📜</span> <span>Past Orders</span></div>
              <div class="flex items-center gap-2"><span>⭐</span> <span>Recent Preferences</span></div>
              <div class="flex items-center gap-2"><span>🔍</span> <span>Semantic Similarity</span></div>
            </div>

            <div v-if="customerScores" class="mt-4 space-y-2">
              <div
                v-for="(score, itemId) in customerScores"
                :key="`c-${itemId}`"
                class="flex items-center justify-between bg-white p-2 rounded border border-purple-100"
              >
                <span class="text-xs font-medium text-gray-700">{{ itemId }}</span>
                <span class="text-sm font-bold text-purple-600">{{ score.toFixed(1) }}</span>
              </div>
            </div>
            <div v-else class="text-center text-gray-400 text-sm py-8">
              Click "Generate Ranking" to see scores
            </div>
          </div>
        </div>

        <!-- Lane 3: Final Ranking -->
        <div class="bg-green-50 rounded-xl border-2 border-green-200 overflow-hidden">
          <div class="bg-green-600 text-white px-4 py-3 font-semibold">
            🎯 Final Ranking
          </div>
          <div class="p-4">
            <div class="text-xs font-mono bg-gray-100 border border-gray-300 p-2 rounded mb-4 text-center font-semibold">
              0.6 × R + 0.4 × C
            </div>

            <div v-if="finalRanking" class="space-y-2">
              <div
                v-for="(item, idx) in finalRanking"
                :key="item.item_id"
                class="bg-white p-3 rounded border border-green-100 hover:border-green-300 transition"
              >
                <div class="flex items-center justify-between">
                  <div class="flex items-center gap-2">
                    <span class="inline-flex items-center justify-center w-6 h-6 bg-green-600 text-white text-xs font-bold rounded-full">
                      {{ idx + 1 }}
                    </span>
                    <span class="text-sm font-medium text-gray-900">{{ item.item_id }}</span>
                  </div>
                  <span class="text-lg font-bold text-green-600">{{ item.final_score.toFixed(2) }}</span>
                </div>
                <div class="mt-1 text-xs text-gray-500">
                  R: {{ item.restaurant_score.toFixed(1) }} | C: {{ item.customer_score.toFixed(1) }}
                </div>
              </div>
            </div>
            <div v-else class="text-center text-gray-400 text-sm py-8">
              Ranking will appear here
            </div>
          </div>
        </div>
      </div>

      <!-- Formula Explanation -->
      <div v-if="finalRanking && finalRanking.length > 0" class="mt-6 p-4 bg-indigo-50 border border-indigo-200 rounded-lg">
        <h3 class="font-semibold text-gray-900 mb-2">How it works:</h3>
        <ul class="text-sm text-gray-700 space-y-1">
          <li>• <strong>Restaurant Score (R):</strong> Profitability, inventory, season, and other restaurant factors</li>
          <li>• <strong>Customer Score (C):</strong> Past orders, preferences, and semantic item similarity</li>
          <li>• <strong>Final Score:</strong> 60% restaurant data + 40% customer data = personalized ranking</li>
        </ul>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'

interface RankingItem {
  item_id: string
  final_score: number
  restaurant_score: number
  customer_score: number
}

const restaurantScores = ref<Record<string, number> | null>(null)
const customerScores = ref<Record<string, number> | null>(null)
const finalRanking = ref<RankingItem[] | null>(null)
const loading = ref(false)
const error = ref('')

// Mock data - in production, get these from route params or API
const restaurantId = 'rest-1'
const customerId = 'cust-1'
const itemIds = ['item-1', 'item-2', 'item-3', 'item-4', 'item-5']

async function loadRanking() {
  loading.value = true
  error.value = ''
  restaurantScores.value = null
  customerScores.value = null
  finalRanking.value = null

  try {
    // Step 1: Get restaurant score
    const resRes = await fetch('/api/ai/menu-ranking/restaurant-score', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        restaurant_id: restaurantId,
        item_ids: itemIds
      })
    })
    if (!resRes.ok) throw new Error(`Restaurant score fetch failed: ${resRes.statusText}`)
    const resData = await resRes.json()
    restaurantScores.value = resData.scores

    // Step 2: Get customer score
    const custRes = await fetch('/api/ai/menu-ranking/customer-score', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        customer_id: customerId,
        item_ids: itemIds
      })
    })
    if (!custRes.ok) throw new Error(`Customer score fetch failed: ${custRes.statusText}`)
    const custData = await custRes.json()
    customerScores.value = custData.scores

    // Step 3: Get final ranking
    const finalRes = await fetch('/api/ai/menu-ranking/final', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        restaurant_id: restaurantId,
        customer_id: customerId,
        item_ids: itemIds
      })
    })
    if (!finalRes.ok) throw new Error(`Final ranking fetch failed: ${finalRes.statusText}`)
    const finalData = await finalRes.json()
    finalRanking.value = finalData.ranking
  } catch (err: any) {
    error.value = err?.message || 'Failed to load ranking'
    console.error('Ranking error:', err)
  } finally {
    loading.value = false
  }
}

// Auto-load on mount
onMounted(() => {
  loadRanking()
})
</script>

<style scoped>
/* Smooth transitions for score updates */
div {
  transition: border-color 0.2s ease;
}
</style>
