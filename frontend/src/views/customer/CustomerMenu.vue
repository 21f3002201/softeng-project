<template>
  <div class="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-purple-50 text-gray-800">
    <main class="px-6 py-6 max-w-7xl mx-auto space-y-6">
      <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h1 class="text-2xl font-semibold text-gray-900">Menu</h1>
          <p v-if="tableNumber" class="text-sm text-gray-600">Table: {{ tableNumber }}</p>
        </div>

        <button
          type="button"
          class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition"
          @click="router.push('/customer/cart')"
        >
          View Cart ({{ cart.count }})
        </button>
      </div>

      <section class="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div class="bg-white rounded-2xl border border-gray-200 lg:col-span-4 xl:col-span-3">
          <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
            <h2 class="text-base font-semibold text-gray-900">Categories</h2>
            <div class="text-xs text-gray-500">Browse</div>
          </div>

          <div class="p-4 space-y-3">
            <div
              v-for="cat in categories"
              :key="cat.id"
              class="rounded-xl border p-3 transition"
              :class="
                cat.id === selectedCategoryId
                  ? 'border-indigo-200 bg-indigo-50/40'
                  : 'border-gray-200 hover:bg-gray-50'
              "
            >
              <button
                type="button"
                class="w-full flex items-center justify-between gap-3"
                @click="selectedCategoryId = cat.id"
              >
                <span
                  class="text-sm font-semibold"
                  :class="cat.id === selectedCategoryId ? 'text-indigo-700' : 'text-gray-900'"
                >
                  {{ cat.name }}
                </span>
                <span
                  class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium"
                  :class="cat.id === selectedCategoryId ? 'bg-indigo-100 text-indigo-700' : 'bg-gray-100 text-gray-700'"
                >
                  {{ dishCount(cat.id) }}
                </span>
              </button>
            </div>
          </div>
        </div>

        <div class="bg-white rounded-2xl border border-gray-200 lg:col-span-8 xl:col-span-9">
          <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 px-5 py-4 border-b border-gray-200">
            <div>
              <h2 class="text-base font-semibold text-gray-900">Menu</h2>
              <p class="text-sm text-gray-500">
                Category: <span class="font-medium text-gray-700">{{ selectedCategoryName }}</span>
                • {{ displayedDishes.length }} item(s)
              </p>
              <p v-if="semanticActive" class="text-xs text-indigo-600 mt-1">
                Semantic search active for "{{ menuQuery.trim() }}"
              </p>
              <p v-if="semanticError" class="text-xs text-amber-600 mt-1">
                {{ semanticError }}. Showing normal search results.
              </p>
              <p v-if="semanticFallbackMode" class="text-xs text-amber-600 mt-1">
                Embedding mode is unavailable right now; using fallback text search.
              </p>
              <p v-if="menuLoadError" class="text-xs text-rose-600 mt-1">
                {{ menuLoadError }}
              </p>
            </div>

            <div class="flex flex-wrap items-center gap-2">
              <div class="inline-flex rounded-lg border border-gray-300 overflow-hidden">
                <button
                  type="button"
                  class="px-3 py-2 text-sm"
                  :class="vegFilter === 'all' ? 'bg-indigo-50 text-indigo-700' : 'bg-white text-gray-700 hover:bg-gray-50'"
                  @click="vegFilter = 'all'"
                >
                  All
                </button>
                <button
                  type="button"
                  class="px-3 py-2 text-sm"
                  :class="vegFilter === 'veg' ? 'bg-indigo-50 text-indigo-700' : 'bg-white text-gray-700 hover:bg-gray-50'"
                  @click="vegFilter = 'veg'"
                >
                  Veg
                </button>
                <button
                  type="button"
                  class="px-3 py-2 text-sm"
                  :class="vegFilter === 'nonveg' ? 'bg-indigo-50 text-indigo-700' : 'bg-white text-gray-700 hover:bg-gray-50'"
                  @click="vegFilter = 'nonveg'"
                >
                  Non-Veg
                </button>
              </div>

              <input
                v-model="menuQuery"
                type="search"
                placeholder="Search dishes..."
                class="w-full sm:w-56 px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
              />
            </div>
          </div>

          <div class="p-5">
            <div class="grid gap-4 [grid-template-columns:repeat(auto-fit,minmax(220px,1fr))]">
              <div
                v-for="dish in displayedDishes"
                :key="dish.id"
                class="rounded-2xl border border-gray-200 bg-white p-4 text-left transition hover:bg-gray-50 hover:border-indigo-200"
              >
                <div class="flex items-start justify-between gap-3">
                  <div class="min-w-0">
                    <div class="text-sm font-semibold text-gray-900 truncate">{{ dish.name }}</div>
                    <div class="mt-2 text-sm font-semibold text-gray-900">₹{{ dish.price }}</div>
                  </div>

                  <span
                    class="shrink-0 inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium"
                    :class="dish.isVeg === true
                      ? 'bg-green-50 text-green-700 border border-green-200'
                      : dish.isVeg === false
                        ? 'bg-red-50 text-red-700 border border-red-200'
                        : 'bg-gray-50 text-gray-700 border border-gray-200'"
                  >
                    {{ dish.isVeg === true ? 'Veg' : dish.isVeg === false ? 'Non-Veg' : 'Recommended' }}
                  </span>
                </div>

                <p v-if="dish.similarity !== undefined" class="mt-2 text-xs text-indigo-600">
                  Match: {{ Math.round(dish.similarity * 100) }}%
                </p>

                <button
                  type="button"
                  class="mt-4 w-full px-3 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition"
                  @click="cart.addItem({ id: dish.id, name: dish.name, price: dish.price })"
                >
                  Add to cart
                </button>
              </div>

              <div v-if="displayedDishes.length === 0" class="col-span-full text-center text-sm text-gray-500 py-10">
                {{ semanticActive ? (semanticLoading ? 'Searching dishes...' : 'No matching dishes found.') : 'No dishes found.' }}
              </div>
            </div>
          </div>
        </div>
      </section>
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from "vue"
import { useRoute, useRouter } from "vue-router"
import { api } from "../../composables/useApi"
import { useCart } from "../../stores/cart"

type VegFilter = "all" | "veg" | "nonveg"

type Category = {
  id: string
  name: string
}

type Dish = {
  id: string
  name: string
  categoryId: string
  isVeg: boolean | null
  price: number
  similarity?: number
}

type SemanticSearchDish = {
  id: string
  name: string
  price: number
  similarity: number
}

type SemanticSearchResponse = {
  query: string
  results: SemanticSearchDish[]
}

type BackendMenuDish = {
  id: string
  name: string
  price: number
}

type AiHealthResponse = {
  openai_check_ok: boolean
}

const route = useRoute()
const router = useRouter()
const cart = useCart()

const tableNumber = computed(() => route.query.table)

const categories = ref<Category[]>([{ id: "all", name: "All Dishes" }])

const dishes = ref<Dish[]>([])

const selectedCategoryId = ref<string>(categories.value[0]?.id ?? "all")
const vegFilter = ref<VegFilter>("all")
const menuQuery = ref("")
const semanticResults = ref<Dish[]>([])
const semanticLoading = ref(false)
const semanticError = ref("")
const menuLoadError = ref("")
const semanticFallbackMode = ref(false)
const restaurantId = localStorage.getItem("restaurant_id")
let semanticSearchTimer: ReturnType<typeof setTimeout> | null = null

const selectedCategoryName = computed(() => {
  return categories.value.find((c) => c.id === selectedCategoryId.value)?.name ?? "Menu"
})

const filteredDishes = computed(() => {
  const q = menuQuery.value.trim().toLowerCase()

  return dishes.value
    .filter((d) => selectedCategoryId.value === "all" || d.categoryId === selectedCategoryId.value)
    .filter((d) => {
      if (vegFilter.value === "all") return true
      if (vegFilter.value === "veg") return d.isVeg
      return !d.isVeg
    })
    .filter((d) => (q ? d.name.toLowerCase().includes(q) : true))
})

const semanticActive = computed(() => menuQuery.value.trim().length >= 2)

const displayedDishes = computed(() => {
  if (!semanticActive.value) return filteredDishes.value
  if (semanticError.value || semanticResults.value.length === 0) return filteredDishes.value

  return semanticResults.value.filter((d) => {
    if (vegFilter.value === "all") return true
    if (vegFilter.value === "veg") return d.isVeg === true
    return d.isVeg === false
  })
})

async function runSemanticSearch(query: string) {
  semanticLoading.value = true
  semanticError.value = ""
  try {
    const { data } = await api.get<SemanticSearchResponse>("/ai/semantic/search", {
      params: {
        query,
        restaurant_id: restaurantId ?? undefined,
        limit: 12,
      },
    })
    semanticResults.value = data.results.map((row) => ({
      id: row.id,
      name: row.name,
      categoryId: "all",
      isVeg: null,
      price: row.price,
      similarity: row.similarity,
    }))
    // Merge back the full data from dishes to preserve isVeg and other properties
    semanticResults.value = semanticResults.value.map((result) => {
      const fullItem = dishes.value.find((d) => d.id === result.id)
      return fullItem ? { ...fullItem, similarity: result.similarity } : result
    })
  } catch {
    semanticError.value = "Semantic search unavailable right now"
    semanticResults.value = []
  } finally {
    semanticLoading.value = false
  }
}

async function loadMenuFromBackend() {
  if (!restaurantId) {
    menuLoadError.value = "Restaurant is not selected. Please open menu via restaurant QR link."
    dishes.value = []
    return
  }

  menuLoadError.value = ""
  try {
    const { data } = await api.get<BackendMenuDish[]>(`/customer/menu/${restaurantId}`)
    dishes.value = data.map((row) => ({
      id: row.id,
      name: row.name,
      categoryId: "all",
      isVeg: null,
      price: Number(row.price),
    }))
  } catch {
    menuLoadError.value = "Unable to load menu from backend right now."
    dishes.value = []
  }
}

async function checkSemanticMode() {
  try {
    const { data } = await api.get<AiHealthResponse>("/ai/health", {
      params: { deep_openai_check: true },
    })
    semanticFallbackMode.value = !data.openai_check_ok
  } catch {
    semanticFallbackMode.value = false
  }
}

onMounted(async () => {
  await loadMenuFromBackend()
  await checkSemanticMode()
})

watch(menuQuery, (value) => {
  const query = value.trim()
  if (semanticSearchTimer) clearTimeout(semanticSearchTimer)

  if (query.length < 2) {
    semanticResults.value = []
    semanticError.value = ""
    semanticLoading.value = false
    return
  }

  semanticSearchTimer = setTimeout(() => {
    runSemanticSearch(query)
  }, 350)
})

function dishCount(categoryId: string) {
  if (categoryId === "all") return dishes.value.length
  return dishes.value.filter((d) => d.categoryId === categoryId).length
}
</script>