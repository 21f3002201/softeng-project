<template>
  <div class="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-purple-50 flex">
    <AdminSidebar
      :sections="sections"
      :active-section-id="activeSectionId"
      role-label="Admin"
      @select="activeSectionId = $event"
    />

    <div class="flex-1 min-w-0">
      <AdminTopbar title="Admin Dashboard" subtitle="Super Admin · All Restaurants" />

      <main class="px-6 py-6 max-w-7xl mx-auto space-y-6">

        <!-- ── DASHBOARD ─────────────────────────────────── -->
        <section v-if="activeSectionId === 'dashboard'" class="space-y-6">
          <SummaryCards :cards="summaryCards" />

          <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <!-- Revenue Bar Chart -->
            <div class="bg-white rounded-2xl border border-gray-200 p-5">
              <h2 class="text-base font-semibold text-gray-900 mb-4">Revenue by Restaurant</h2>
              <div v-if="salesLoading" class="h-64 flex items-center justify-center text-gray-400">Loading…</div>
              <div v-else-if="salesData.length === 0" class="h-64 flex items-center justify-center text-gray-400">No sales data yet</div>
              <div v-else class="relative h-64 w-full">
                <canvas ref="barChartRef"></canvas>
              </div>
            </div>

            <!-- Orders Doughnut Chart -->
            <div class="bg-white rounded-2xl border border-gray-200 p-5">
              <h2 class="text-base font-semibold text-gray-900 mb-4">Orders by Restaurant</h2>
              <div v-if="salesLoading" class="h-64 flex items-center justify-center text-gray-400">Loading…</div>
              <div v-else-if="salesData.length === 0" class="h-64 flex items-center justify-center text-gray-400">No data yet</div>
              <div v-else class="relative h-64 w-full flex items-center justify-center">
                <canvas ref="doughnutChartRef"></canvas>
              </div>
            </div>
          </div>

          <!-- Daily Revenue Line Chart -->
          <div class="bg-white rounded-2xl border border-gray-200 p-5">
            <div class="flex items-center justify-between mb-4">
              <h2 class="text-base font-semibold text-gray-900">Daily Revenue (last 30 days)</h2>
              <span class="text-xs text-gray-400">All restaurants</span>
            </div>
            <div v-if="dailyLoading" class="h-64 flex items-center justify-center text-gray-400">Loading…</div>
            <div v-else-if="dailyData.length === 0" class="h-64 flex items-center justify-center text-gray-400">No orders in last 30 days</div>
            <div v-else class="relative h-64 w-full">
              <canvas ref="lineChartRef"></canvas>
            </div>
          </div>

          <!-- Restaurant Ranking Table -->
          <div class="bg-white rounded-2xl border border-gray-200">
            <div class="px-5 py-4 border-b border-gray-200 flex items-center justify-between">
              <h2 class="text-base font-semibold text-gray-900">Restaurant Ranking</h2>
              <span class="text-xs text-gray-400">by revenue · read-only</span>
            </div>
            <div class="overflow-x-auto">
              <table class="min-w-full text-sm">
                <thead class="bg-gray-50 text-gray-600">
                  <tr>
                    <th class="text-left font-medium px-5 py-3">Rank</th>
                    <th class="text-left font-medium px-5 py-3">Restaurant</th>
                    <th class="text-left font-medium px-5 py-3">City</th>
                    <th class="text-right font-medium px-5 py-3">Revenue</th>
                    <th class="text-right font-medium px-5 py-3">Orders</th>
                    <th class="text-left font-medium px-5 py-3">Status</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(r, i) in sortedSales" :key="r.id" class="border-t border-gray-100">
                    <td class="px-5 py-3 font-medium text-gray-500">{{ i + 1 }}</td>
                    <td class="px-5 py-3 font-medium text-gray-900">{{ r.name }}</td>
                    <td class="px-5 py-3 text-gray-600">{{ r.city }}</td>
                    <td class="px-5 py-3 text-right font-medium text-gray-900">₹{{ r.revenue.toLocaleString('en-IN') }}</td>
                    <td class="px-5 py-3 text-right text-gray-600">{{ r.order_count }}</td>
                    <td class="px-5 py-3">
                      <span class="inline-flex px-2.5 py-1 rounded-full text-xs font-medium"
                        :class="r.blocked ? 'bg-red-50 text-red-700 border border-red-200' : 'bg-green-50 text-green-700 border border-green-200'">
                        {{ r.blocked ? 'Blocked' : 'Active' }}
                      </span>
                    </td>
                  </tr>
                  <tr v-if="salesData.length === 0">
                    <td colspan="6" class="px-5 py-8 text-center text-gray-400">No data</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </section>

        <!-- ── RESTAURANTS CRUD ───────────────────────────── -->
        <section v-else-if="activeSectionId === 'restaurants'" class="space-y-6">

          <!-- List view -->
          <div v-if="!showForm" class="bg-white rounded-2xl border border-gray-200">
            <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 px-5 py-4 border-b border-gray-200">
              <div>
                <h2 class="text-base font-semibold text-gray-900">Restaurants</h2>
                <p class="text-sm text-gray-500">{{ restaurants.length }} total</p>
              </div>
              <div class="flex items-center gap-2">
                <input v-model="restaurantSearch" type="search" placeholder="Search…"
                  class="w-56 px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200" />
                <button @click="openCreate"
                  class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition">
                  + New Restaurant
                </button>
              </div>
            </div>

            <div v-if="restaurantsLoading" class="p-10 text-center text-gray-400">Loading…</div>
            <div v-else class="overflow-x-auto">
              <table class="min-w-full text-sm">
                <thead class="bg-gray-50 text-gray-600">
                  <tr>
                    <th class="text-left font-medium px-5 py-3">Name</th>
                    <th class="text-left font-medium px-5 py-3">City</th>
                    <th class="text-left font-medium px-5 py-3">Email</th>
                    <th class="text-left font-medium px-5 py-3">Phone</th>
                    <th class="text-left font-medium px-5 py-3">Hours</th>
                    <th class="text-left font-medium px-5 py-3">Status</th>
                    <th class="text-right font-medium px-5 py-3">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="r in filteredRestaurants" :key="r.id" class="border-t border-gray-100 hover:bg-gray-50">
                    <td class="px-5 py-3 font-medium text-gray-900">{{ r.name }}</td>
                    <td class="px-5 py-3 text-gray-600">{{ r.city }}, {{ r.state }}</td>
                    <td class="px-5 py-3 text-gray-600">{{ r.email }}</td>
                    <td class="px-5 py-3 text-gray-600">{{ r.ph_no }}</td>
                    <td class="px-5 py-3 text-gray-600">{{ r.opening_time ?? '—' }} – {{ r.closing_time ?? '—' }}</td>
                    <td class="px-5 py-3">
                      <span class="inline-flex px-2.5 py-1 rounded-full text-xs font-medium"
                        :class="r.blocked
                          ? 'bg-red-50 text-red-700 border border-red-200'
                          : 'bg-green-50 text-green-700 border border-green-200'">
                        {{ r.blocked ? 'Blocked' : 'Active' }}
                      </span>
                    </td>
                    <td class="px-5 py-3 text-right space-x-3">
                      <button @click="openEdit(r)" class="text-indigo-600 hover:text-indigo-800 font-medium">Edit</button>
                      <button @click="confirmDelete(r.id)" class="text-red-500 hover:text-red-700 font-medium">Delete</button>
                    </td>
                  </tr>
                  <tr v-if="filteredRestaurants.length === 0">
                    <td colspan="7" class="px-5 py-8 text-center text-gray-400">No restaurants found</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- Create / Edit Form -->
          <div v-else class="bg-white rounded-2xl border border-gray-200 p-6 max-w-2xl">
            <h2 class="text-base font-semibold text-gray-900 mb-5">
              {{ editingId ? 'Edit Restaurant' : 'New Restaurant' }}
            </h2>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label class="block text-xs font-medium text-gray-600 mb-1">Name *</label>
                <input v-model="form.name" type="text"
                  class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200" />
              </div>
              <div>
                <label class="block text-xs font-medium text-gray-600 mb-1">Email *</label>
                <input v-model="form.email" type="email"
                  class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200" />
              </div>
              <div>
                <label class="block text-xs font-medium text-gray-600 mb-1">Phone *</label>
                <input v-model="form.ph_no" type="text"
                  class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200" />
              </div>
              <div>
                <label class="block text-xs font-medium text-gray-600 mb-1">City *</label>
                <input v-model="form.city" type="text"
                  class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200" />
              </div>
              <div>
                <label class="block text-xs font-medium text-gray-600 mb-1">State *</label>
                <input v-model="form.state" type="text"
                  class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200" />
              </div>
              <div>
                <label class="block text-xs font-medium text-gray-600 mb-1">Pincode *</label>
                <input v-model.number="form.pincode" type="number"
                  class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200" />
              </div>
              <div class="sm:col-span-2">
                <label class="block text-xs font-medium text-gray-600 mb-1">Address *</label>
                <input v-model="form.address" type="text"
                  class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200" />
              </div>
              <div>
                <label class="block text-xs font-medium text-gray-600 mb-1">Opening Time</label>
                <input v-model="form.opening_time" type="time"
                  class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200" />
              </div>
              <div>
                <label class="block text-xs font-medium text-gray-600 mb-1">Closing Time</label>
                <input v-model="form.closing_time" type="time"
                  class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200" />
              </div>
              <div>
                <label class="block text-xs font-medium text-gray-600 mb-1">No. of Employees</label>
                <input v-model.number="form.no_of_employees" type="number" min="0"
                  class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200" />
              </div>
              <div class="flex items-center gap-3 pt-5">
                <input v-model="form.blocked" type="checkbox" id="blocked" class="rounded" />
                <label for="blocked" class="text-sm text-gray-700">Block this restaurant</label>
              </div>
            </div>

            <p v-if="formError" class="mt-3 text-red-500 text-sm">{{ formError }}</p>

            <div class="mt-6 flex items-center gap-3">
              <button @click="cancelForm"
                class="px-4 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50">
                Cancel
              </button>
              <button @click="submitForm" :disabled="formLoading"
                class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 disabled:opacity-60 transition">
                {{ formLoading ? 'Saving…' : editingId ? 'Update' : 'Create' }}
              </button>
            </div>
          </div>
        </section>

        <!-- ── FALLBACK ───────────────────────────────────── -->
        <section v-else class="bg-white rounded-2xl border border-gray-200 p-8 text-center text-gray-400">
          Coming soon.
        </section>

      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, nextTick, reactive, watch } from 'vue'
import AdminSidebar from '../../components/admin/AdminSidebar.vue'
import AdminTopbar from '../../components/admin/AdminTopbar.vue'
import SummaryCards from '../../components/admin/SummaryCards.vue'
import { api } from '../../composables/useApi'
import { Chart, registerables } from 'chart.js'
Chart.register(...registerables)

// ── Sidebar ───────────────────────────────────────────────────────────────────
const sections = [
  { id: 'dashboard',   label: 'Dashboard'    },
  { id: 'restaurants', label: 'Restaurants'  },
  { id: 'settings',    label: 'Settings'     },
]
const activeSectionId = ref('dashboard')

// ── Types ─────────────────────────────────────────────────────────────────────
type Restaurant = {
  id: string; name: string; address: string; ph_no: string; email: string
  city: string; state: string; pincode: number; no_of_employees: number
  blocked: boolean; opening_time: string | null; closing_time: string | null
  manager_id: string | null; created_at: string | null
}

type SalesRow = {
  id: string; name: string; city: string; blocked: boolean
  order_count: number; revenue: number
}

type DailyRow = { date: string; orders: number; revenue: number }

// ── Restaurants ───────────────────────────────────────────────────────────────
const restaurants      = ref<Restaurant[]>([])
const restaurantsLoading = ref(false)
const restaurantSearch = ref('')

const filteredRestaurants = computed(() => {
  const q = restaurantSearch.value.trim().toLowerCase()
  if (!q) return restaurants.value
  return restaurants.value.filter(
    (r) => r.name.toLowerCase().includes(q) ||
           r.city.toLowerCase().includes(q) ||
           r.email.toLowerCase().includes(q)
  )
})

async function loadRestaurants() {
  restaurantsLoading.value = true
  try {
    const { data } = await api.get<Restaurant[]>('/admin/restaurants')
    restaurants.value = data
  } finally {
    restaurantsLoading.value = false
  }
}

// ── Form ──────────────────────────────────────────────────────────────────────
const showForm    = ref(false)
const editingId   = ref<string | null>(null)
const formLoading = ref(false)
const formError   = ref('')

const form = reactive({
  name: '', address: '', ph_no: '', email: '',
  city: '', state: '', pincode: 0, no_of_employees: 0,
  opening_time: '', closing_time: '', blocked: false,
})

function openCreate() {
  editingId.value = null
  Object.assign(form, {
    name: '', address: '', ph_no: '', email: '',
    city: '', state: '', pincode: 0, no_of_employees: 0,
    opening_time: '', closing_time: '', blocked: false,
  })
  formError.value = ''
  showForm.value = true
}

function openEdit(r: Restaurant) {
  editingId.value = r.id
  Object.assign(form, {
    name: r.name, address: r.address, ph_no: r.ph_no, email: r.email,
    city: r.city, state: r.state, pincode: r.pincode,
    no_of_employees: r.no_of_employees,
    opening_time: r.opening_time ?? '',
    closing_time: r.closing_time ?? '',
    blocked: r.blocked,
  })
  formError.value = ''
  showForm.value = true
}

function cancelForm() {
  showForm.value = false
  editingId.value = null
}

async function submitForm() {
  if (!form.name || !form.email || !form.ph_no || !form.city || !form.state || !form.address) {
    formError.value = 'Please fill in all required fields.'
    return
  }
  formError.value = ''
  formLoading.value = true
  try {
    const payload = { ...form }
    if (!payload.opening_time) delete (payload as Record<string, unknown>).opening_time
    if (!payload.closing_time) delete (payload as Record<string, unknown>).closing_time

    if (editingId.value) {
      const { data } = await api.put<Restaurant>(`/admin/restaurants/${editingId.value}`, payload)
      const idx = restaurants.value.findIndex((r) => r.id === editingId.value)
      if (idx >= 0) restaurants.value[idx] = data
    } else {
      const { data } = await api.post<Restaurant>('/admin/restaurants', payload)
      restaurants.value.unshift(data)
    }
    cancelForm()
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } } }
    formError.value = err?.response?.data?.detail ?? 'Failed to save.'
  } finally {
    formLoading.value = false
  }
}

async function confirmDelete(id: string) {
  if (!confirm('Delete this restaurant? This cannot be undone.')) return
  try {
    await api.delete(`/admin/restaurants/${id}`)
    restaurants.value = restaurants.value.filter((r) => r.id !== id)
  } catch {
    alert('Failed to delete.')
  }
}

// ── Sales data ────────────────────────────────────────────────────────────────
const salesData    = ref<SalesRow[]>([])
const dailyData    = ref<DailyRow[]>([])
const salesLoading = ref(true)
const dailyLoading = ref(true)

const sortedSales = computed(() =>
  [...salesData.value].sort((a, b) => b.revenue - a.revenue)
)

const summaryCards = computed(() => [
  { label: 'Total Restaurants', value: String(restaurants.value.length),                                          helper: 'All locations'      },
  { label: 'Active',            value: String(restaurants.value.filter((r) => !r.blocked).length),                helper: 'Open restaurants'   },
  { label: 'Total Revenue',     value: '₹' + salesData.value.reduce((s, r) => s + r.revenue, 0).toLocaleString('en-IN'), helper: 'All time'     },
  { label: 'Total Orders',      value: String(salesData.value.reduce((s, r) => s + r.order_count, 0)),            helper: 'All restaurants'    },
])

// Chart refs
const barChartRef      = ref<HTMLCanvasElement | null>(null)
const doughnutChartRef = ref<HTMLCanvasElement | null>(null)
const lineChartRef     = ref<HTMLCanvasElement | null>(null)
let barChart:      Chart | null = null
let doughnutChart: Chart | null = null
let lineChart:     Chart | null = null

const COLORS = ['#6366f1','#8b5cf6','#ec4899','#f59e0b','#10b981','#3b82f6','#f97316','#14b8a6']

async function loadSales() {
  salesLoading.value = true
  try {
    const { data } = await api.get<SalesRow[]>('/admin/sales/summary')
    salesData.value = data
  } catch(e) {
    console.error('[Admin] loadSales error:', e)
  } finally {
    salesLoading.value = false
  }
}

async function loadDailyData() {
  dailyLoading.value = true
  try {
    const { data } = await api.get<DailyRow[]>('/admin/sales/daily')
    dailyData.value = data
  } catch(e) {
    console.error('[Admin] loadDailyData error:', e)
  } finally {
    dailyLoading.value = false
  }
}

function renderBarChart() {
  if (!barChartRef.value || salesData.value.length === 0) return
  barChart?.destroy()
  barChart = new Chart(barChartRef.value, {
    type: 'bar',
    data: {
      labels: salesData.value.map((r) => r.name.length > 14 ? r.name.slice(0,14)+'…' : r.name),
      datasets: [{
        label: 'Revenue (₹)',
        data: salesData.value.map((r) => r.revenue),
        backgroundColor: COLORS,
        borderRadius: 8,
        borderSkipped: false,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: (ctx) => ` ₹${Number(ctx.raw).toLocaleString('en-IN')}`,
          },
        },
      },
      scales: {
        y: { beginAtZero: true, grid: { color: 'rgba(0,0,0,0.05)' }, ticks: { callback: (v) => '₹' + Number(v).toLocaleString('en-IN') } },
        x: { grid: { display: false } },
      },
    },
  })
}

function renderDoughnutChart() {
  if (!doughnutChartRef.value || salesData.value.length === 0) return
  doughnutChart?.destroy()
  doughnutChart = new Chart(doughnutChartRef.value, {
    type: 'doughnut',
    data: {
      labels: salesData.value.map((r) => r.name),
      datasets: [{
        data: salesData.value.map((r) => r.order_count),
        backgroundColor: COLORS,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
    },
  })
}

function renderLineChart() {
  if (!lineChartRef.value || dailyData.value.length === 0) return
  lineChart?.destroy()
  lineChart = new Chart(lineChartRef.value, {
    type: 'line',
    data: {
      labels: dailyData.value.map((r) => {
        const d = new Date(r.date)
        return d.toLocaleDateString('en-IN', { day: '2-digit', month: 'short' })
      }),
      datasets: [
        {
          label: 'Revenue (₹)',
          data: dailyData.value.map((r) => r.revenue),
          borderColor: '#6366f1',
          backgroundColor: 'rgba(99,102,241,0.10)',
          tension: 0.4,
          fill: true,
          pointRadius: 4,
          pointHoverRadius: 6,
          yAxisID: 'y',
        },
        {
          label: 'Orders',
          data: dailyData.value.map((r) => r.orders),
          borderColor: '#10b981',
          backgroundColor: 'transparent',
          tension: 0.4,
          fill: false,
          pointRadius: 3,
          borderDash: [4, 3],
          yAxisID: 'y1',
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: 'index', intersect: false },
      plugins: {
        legend: { position: 'top', labels: { boxWidth: 12, font: { size: 11 } } },
        tooltip: {
          callbacks: {
            label: (ctx) => ctx.datasetIndex === 0
              ? ` ₹${Number(ctx.raw).toLocaleString('en-IN')}`
              : ` ${ctx.raw} orders`,
          },
        },
      },
      scales: {
        y:  { beginAtZero: true, position: 'left',  grid: { color: 'rgba(0,0,0,0.05)' }, ticks: { callback: (v) => '₹' + Number(v).toLocaleString('en-IN') } },
        y1: { beginAtZero: true, position: 'right', grid: { drawOnChartArea: false }, ticks: { stepSize: 1 } },
        x:  { grid: { display: false } },
      },
    },
  })
}

// Watch salesData — renders charts only after canvas is in DOM
watch(salesLoading, async (loading) => {
  if (!loading && salesData.value.length > 0) {
    await nextTick()
    await nextTick() // two ticks needed: first renders v-else, second mounts canvas
    renderBarChart()
    renderDoughnutChart()
  }
})

watch(dailyLoading, async (loading) => {
  if (!loading && dailyData.value.length > 0) {
    await nextTick()
    await nextTick()
    renderLineChart()
  }
})

onMounted(() => {
  loadRestaurants()
  loadSales()
  loadDailyData()
})
</script>