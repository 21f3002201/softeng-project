<template>
  <div class="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-purple-50 text-gray-800 flex">
    <AdminSidebar
      :sections="sections"
      :active-section-id="activeSectionId"
      role-label="Manager"
      @select="activeSectionId = $event"
    />

    <div class="flex-1 min-w-0">
      <AdminTopbar title="Manager Dashboard" :subtitle="`Manager · Restaurant ${restaurantId}`" />

      <main class="px-6 py-6 max-w-7xl mx-auto space-y-6">

        <!-- ── DASHBOARD ─────────────────────────────────────── -->
        <section v-if="activeSectionId === 'dashboard'" class="space-y-6">
          <SummaryCards :cards="summaryCards" />
          <div class="bg-white rounded-2xl border border-gray-200 p-8 text-center text-gray-400">
            More dashboard widgets coming soon.
          </div>
        </section>

        <!-- ── MENU CRUD ──────────────────────────────────────── -->
        <section v-else-if="activeSectionId === 'menu'" class="space-y-6">

          <!-- Toolbar -->
          <div class="bg-white rounded-2xl border border-gray-200">
            <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 px-5 py-4 border-b border-gray-200">
              <div>
                <h2 class="text-base font-semibold text-gray-900">Menu Items</h2>
                <p class="text-sm text-gray-500">{{ filteredItems.length }} item(s) · manage your menu</p>
              </div>
              <div class="flex flex-wrap items-center gap-2">
                <!-- Veg filter -->
                <div class="inline-flex rounded-lg border border-gray-300 overflow-hidden">
                  <button v-for="f in vegFilters" :key="f.value" type="button"
                    class="px-3 py-2 text-sm"
                    :class="vegFilter === f.value ? 'bg-indigo-50 text-indigo-700' : 'bg-white text-gray-700 hover:bg-gray-50'"
                    @click="vegFilter = f.value">{{ f.label }}
                  </button>
                </div>
                <!-- Availability filter -->
                <label class="flex items-center gap-2 text-sm text-gray-700 cursor-pointer">
                  <input v-model="showUnavailable" type="checkbox" class="rounded" />
                  Show unavailable
                </label>
                <input
                  v-model="menuQuery"
                  type="search"
                  placeholder="Search dishes…"
                  class="w-52 px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                />
                <button
                  @click="openNewItem"
                  class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition"
                >
                  + Add Dish
                </button>
                <button
                  @click="reindexSemanticMenu"
                  :disabled="semanticReindexing"
                  class="px-4 py-2 rounded-lg border border-indigo-200 text-indigo-700 text-sm font-medium hover:bg-indigo-50 transition disabled:opacity-60"
                >
                  {{ semanticReindexing ? 'Reindexing…' : 'Reindex Semantic' }}
                </button>
              </div>
            </div>
            <p
              v-if="semanticMessage"
              class="px-5 py-2 text-xs"
              :class="semanticError ? 'text-red-600' : 'text-emerald-600'"
            >
              {{ semanticMessage }}
            </p>

            <!-- Loading -->
            <div v-if="menuLoading" class="p-10 text-center text-gray-400">Loading menu…</div>

            <!-- Grid of dish cards -->
            <div v-else class="p-5">
              <div class="grid gap-4 [grid-template-columns:repeat(auto-fill,minmax(220px,1fr))]">

                <div
                  v-for="item in filteredItems"
                  :key="item.id"
                  class="rounded-2xl border border-gray-200 bg-white overflow-hidden transition hover:border-indigo-200 hover:shadow-sm"
                  :class="!item.is_available ? 'opacity-60' : ''"
                >
                  <!-- Image -->
                  <div class="h-32 bg-gray-100 flex items-center justify-center overflow-hidden">
                    <img
                      v-if="item.image_base64"
                      :src="item.image_base64.startsWith('data:') ? item.image_base64 : `data:image/jpeg;base64,${item.image_base64}`"
                      class="w-full h-full object-cover"
                      alt=""
                    />
                    <span v-else class="text-xs text-gray-400">No image</span>
                  </div>

                  <div class="p-4 space-y-2">
                    <div class="flex items-start justify-between gap-2">
                      <span class="text-sm font-semibold text-gray-900 leading-snug">{{ item.name }}</span>
                      <span class="shrink-0 inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium"
                        :class="item.is_available
                          ? 'bg-green-50 text-green-700 border border-green-200'
                          : 'bg-gray-100 text-gray-500 border border-gray-200'">
                        {{ item.is_available ? 'Available' : 'Unavailable' }}
                      </span>
                    </div>
                    <p v-if="item.description" class="text-xs text-gray-500 line-clamp-2">{{ item.description }}</p>
                    <div class="text-sm font-semibold text-gray-900">₹{{ item.price.toFixed(2) }}</div>

                    <div class="pt-2 flex items-center gap-2">
                      <button
                        @click="openEditItem(item)"
                        class="flex-1 px-3 py-1.5 rounded-lg border border-gray-300 text-xs text-gray-700 hover:bg-gray-50 transition"
                      >Edit</button>
                      <button
                        @click="toggleAvailability(item)"
                        class="flex-1 px-3 py-1.5 rounded-lg border text-xs transition"
                        :class="item.is_available
                          ? 'border-yellow-200 text-yellow-700 hover:bg-yellow-50'
                          : 'border-green-200 text-green-700 hover:bg-green-50'"
                      >{{ item.is_available ? 'Disable' : 'Enable' }}</button>
                    </div>
                  </div>
                </div>

                <!-- Add new placeholder card -->
                <button
                  type="button"
                  class="rounded-2xl border-2 border-dashed border-gray-300 bg-white p-4 flex flex-col items-center justify-center min-h-[200px] text-gray-700 hover:bg-gray-50 hover:border-indigo-300 transition"
                  @click="openNewItem"
                >
                  <div class="text-3xl leading-none text-indigo-700">+</div>
                  <div class="mt-2 text-sm font-semibold text-gray-900">Add Dish</div>
                </button>

              </div>
              <p v-if="filteredItems.length === 0 && !menuLoading" class="text-center text-gray-400 py-10">No items found.</p>
            </div>
          </div>
        </section>

        <!-- ── OTHER SECTIONS ─────────────────────────────────── -->
        <section v-else class="bg-white rounded-2xl border border-gray-200 p-8 text-center text-gray-400">
          Coming soon.
        </section>

      </main>
    </div>

    <!-- ══ DISH MODAL ════════════════════════════════════════════ -->
    <Teleport to="body">
      <div v-if="isModalOpen" class="fixed inset-0 z-50 overflow-y-auto">
        <div class="absolute inset-0 bg-black/40" @click="closeModal" />

        <div class="relative mx-auto my-10 w-[92%] max-w-3xl">
          <div class="bg-white rounded-2xl border border-gray-200 overflow-hidden shadow-xl">

            <!-- Modal header -->
            <div class="flex items-center justify-between px-6 py-4 border-b border-gray-200">
              <h3 class="text-base font-semibold text-gray-900">
                {{ draft.id ? 'Edit Dish' : 'New Dish' }}
              </h3>
              <button @click="closeModal"
                class="px-3 py-1.5 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50">
                Close
              </button>
            </div>

            <!-- Modal body -->
            <div class="p-6 grid grid-cols-1 lg:grid-cols-3 gap-6">

              <!-- Left col: image + availability -->
              <div class="space-y-4">
                <!-- Image preview -->
                <div class="h-44 rounded-2xl border border-dashed border-gray-300 bg-gray-50 flex items-center justify-center overflow-hidden">
                  <img
                    v-if="draft.image_base64"
                    :src="draft.image_base64.startsWith('data:') ? draft.image_base64 : `data:image/jpeg;base64,${draft.image_base64}`"
                    class="w-full h-full object-cover rounded-2xl"
                    alt=""
                  />
                  <span v-else class="text-sm text-gray-400">Image preview</span>
                </div>

                <!-- Image upload -->
                <div>
                  <label class="block text-xs font-medium text-gray-600 mb-1">Upload Image</label>
                  <input
                    type="file"
                    accept="image/*"
                    class="block w-full text-xs text-gray-600 file:mr-3 file:py-1.5 file:px-3 file:rounded-lg file:border-0 file:text-xs file:bg-indigo-50 file:text-indigo-700 hover:file:bg-indigo-100"
                    @change="onImageUpload"
                  />
                  <p class="text-xs text-gray-400 mt-1">Stored as base64 in DB</p>
                </div>

                <!-- Availability toggle -->
                <label class="flex items-center gap-3 cursor-pointer">
                  <div
                    class="relative w-10 h-6 rounded-full transition"
                    :class="draft.is_available ? 'bg-indigo-600' : 'bg-gray-300'"
                    @click="draft.is_available = !draft.is_available"
                  >
                    <div class="absolute top-1 left-1 w-4 h-4 bg-white rounded-full shadow transition-transform"
                      :class="draft.is_available ? 'translate-x-4' : 'translate-x-0'" />
                  </div>
                  <span class="text-sm text-gray-700">{{ draft.is_available ? 'Available' : 'Unavailable' }}</span>
                </label>
              </div>

              <!-- Right col: form fields -->
              <div class="lg:col-span-2 space-y-4">

                <div>
                  <label class="block text-xs font-medium text-gray-600 mb-1">Dish Name *</label>
                  <input v-model="draft.name" type="text"
                    class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                    placeholder="e.g. Paneer Tikka" />
                </div>

                <div>
                  <label class="block text-xs font-medium text-gray-600 mb-1">Description</label>
                  <textarea v-model="draft.description" rows="2"
                    class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200 resize-none"
                    placeholder="Short description…" />
                </div>

                <div>
                  <label class="block text-xs font-medium text-gray-600 mb-1">Price (₹) *</label>
                  <input v-model.number="draft.price" type="number" min="0.01" step="0.01"
                    class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200" />
                </div>

                <!-- Raw Materials (JSONB) -->
                <div class="rounded-2xl border border-gray-200 overflow-hidden">
                  <div class="flex items-center justify-between px-4 py-3 border-b border-gray-200 bg-gray-50">
                    <div>
                      <div class="text-sm font-semibold text-gray-900">Raw Materials</div>
                      <div class="text-xs text-gray-500">Stored as JSONB</div>
                    </div>
                    <button type="button"
                      class="px-3 py-1.5 rounded-lg border border-gray-300 text-xs text-gray-700 hover:bg-white"
                      @click="addRawMaterial">+ Add
                    </button>
                  </div>

                  <div class="overflow-x-auto">
                    <table class="min-w-full text-sm">
                      <thead class="bg-gray-50 text-gray-600">
                        <tr>
                          <th class="text-left font-medium px-4 py-2">Ingredient</th>
                          <th class="text-left font-medium px-4 py-2">Quantity</th>
                          <th class="text-right font-medium px-4 py-2">–</th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr v-for="(rm, idx) in draft.raw_materials" :key="idx" class="border-t border-gray-100">
                          <td class="px-4 py-2">
                            <input v-model="rm.name" type="text" placeholder="e.g. Paneer"
                              class="w-full px-2 py-1.5 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200" />
                          </td>
                          <td class="px-4 py-2">
                            <input v-model="rm.quantity" type="text" placeholder="e.g. 200g"
                              class="w-full px-2 py-1.5 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200" />
                          </td>
                          <td class="px-4 py-2 text-right">
                            <button @click="removeRawMaterial(idx)"
                              class="text-xs text-red-500 hover:text-red-700">Remove</button>
                          </td>
                        </tr>
                        <tr v-if="draft.raw_materials.length === 0" class="border-t border-gray-100">
                          <td colspan="3" class="px-4 py-5 text-center text-gray-400 text-xs">No raw materials added</td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                </div>

                <p v-if="modalError" class="text-red-500 text-sm">{{ modalError }}</p>

                <!-- Actions -->
                <div class="flex items-center justify-end gap-3 pt-1">
                  <button @click="closeModal"
                    class="px-4 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50">
                    Cancel
                  </button>
                  <button v-if="draft.id" @click="confirmDelete"
                    class="px-4 py-2 rounded-lg border border-red-200 text-sm text-red-600 hover:bg-red-50">
                    Delete
                  </button>
                  <button @click="saveItem" :disabled="saving"
                    class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 disabled:opacity-60 transition">
                    {{ saving ? 'Saving…' : 'Save' }}
                  </button>
                </div>

              </div>
            </div>

          </div>
        </div>
      </div>
    </Teleport>

  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, reactive } from 'vue'
import AdminSidebar from '../../components/admin/AdminSidebar.vue'
import AdminTopbar from '../../components/admin/AdminTopbar.vue'
import SummaryCards from '../../components/admin/SummaryCards.vue'
import { api } from '../../composables/useApi'

// ── Sidebar ───────────────────────────────────────────────────────────────────
const sections = [
  { id: 'dashboard', label: 'Dashboard' },
  { id: 'menu',      label: 'Menu' },
  { id: 'inventory', label: 'Inventory' },
  { id: 'staff',     label: 'Staff & Shifts' },
  { id: 'tables',    label: 'Tables & Orders' },
  { id: 'kitchen',   label: 'Kitchen Display' },
  { id: 'cashier',   label: 'Billing' },
]
const activeSectionId = ref('dashboard')

// ── Restaurant context ────────────────────────────────────────────────────────
// restaurant_id is a UUID stored in localStorage after login
// Your login endpoint should return it; store it alongside role.
const restaurantId = ref<string>(localStorage.getItem('restaurant_id') ?? '')

// ── Types ─────────────────────────────────────────────────────────────────────
type RawMaterial = { name: string; quantity: string }

type MenuItem = {
  id: string
  restaurant_id: string
  name: string
  description: string | null
  price: number
  is_available: boolean
  image_base64: string
  is_deleted: boolean
  raw_materials: RawMaterial[] | null
}

type ReindexResponse = {
  indexed_count: number
}

// ── Menu state ────────────────────────────────────────────────────────────────
const menuItems   = ref<MenuItem[]>([])
const menuLoading = ref(false)
const menuQuery   = ref('')
const showUnavailable = ref(true)
const semanticReindexing = ref(false)
const semanticMessage = ref('')
const semanticError = ref(false)

type VegFilterVal = 'all' | 'veg' | 'nonveg'
const vegFilter = ref<VegFilterVal>('all')
const vegFilters: Array<{ value: VegFilterVal; label: string }> = [
  { value: 'all',    label: 'All'     },
  { value: 'veg',    label: 'Veg'     },
  { value: 'nonveg', label: 'Non-Veg' },
]

// NOTE: your schema has no is_veg column yet.
// These filter buttons will be functional once you add it to the DB.
// For now vegFilter only affects "all" (no-op for veg/nonveg).
const filteredItems = computed(() => {
  const q = menuQuery.value.trim().toLowerCase()
  return menuItems.value
    .filter((i) => showUnavailable.value ? true : i.is_available)
    .filter((i) => (q ? i.name.toLowerCase().includes(q) : true))
})

const summaryCards = computed(() => [
  { label: 'Total Items',   value: String(menuItems.value.length),                      helper: 'In menu' },
  { label: 'Available',     value: String(menuItems.value.filter((i) => i.is_available).length),  helper: 'Visible to customers' },
  { label: 'Unavailable',   value: String(menuItems.value.filter((i) => !i.is_available).length), helper: 'Hidden from customers' },
  { label: 'Avg Price',     value: menuItems.value.length
      ? '₹' + (menuItems.value.reduce((s, i) => s + i.price, 0) / menuItems.value.length).toFixed(0)
      : '₹0',
    helper: 'Across all items'
  },
])

async function loadMenu() {
  if (!restaurantId.value) return
  menuLoading.value = true
  try {
    const { data } = await api.get<MenuItem[]>('/manager/menu', {
      params: {
        restaurant_id: restaurantId.value,
        include_unavailable: true,
      },
    })
    menuItems.value = data
  } finally {
    menuLoading.value = false
  }
}

async function reindexSemanticMenu() {
  if (!restaurantId.value) {
    semanticError.value = true
    semanticMessage.value = 'Restaurant ID missing. Please log in again.'
    return
  }

  semanticReindexing.value = true
  semanticError.value = false
  semanticMessage.value = ''

  try {
    const { data } = await api.post<ReindexResponse>('/ai/semantic/reindex-menu', null, {
      params: { restaurant_id: restaurantId.value },
    })
    semanticMessage.value = `Semantic index updated for ${data.indexed_count} dish(es).`
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } } }
    semanticError.value = true
    semanticMessage.value = err?.response?.data?.detail ?? 'Semantic reindex failed. Check AI health endpoint.'
  } finally {
    semanticReindexing.value = false
  }
}

async function toggleAvailability(item: MenuItem) {
  try {
    const { data } = await api.patch<{ id: string; is_available: boolean }>(
      `/manager/menu/${item.id}/toggle-availability`
    )
    const target = menuItems.value.find((i) => i.id === item.id)
    if (target) target.is_available = data.is_available
  } catch {
    alert('Failed to toggle availability.')
  }
}

// ── Modal ─────────────────────────────────────────────────────────────────────
const isModalOpen = ref(false)
const saving      = ref(false)
const modalError  = ref('')

const draft = reactive<{
  id: string | null
  name: string
  description: string
  price: number
  is_available: boolean
  image_base64: string
  raw_materials: RawMaterial[]
}>({
  id: null, name: '', description: '', price: 0,
  is_available: true, image_base64: '', raw_materials: [],
})

function openNewItem() {
  Object.assign(draft, {
    id: null, name: '', description: '', price: 0,
    is_available: true, image_base64: '', raw_materials: [],
  })
  modalError.value = ''
  isModalOpen.value = true
}

function openEditItem(item: MenuItem) {
  Object.assign(draft, {
    id: item.id,
    name: item.name,
    description: item.description ?? '',
    price: item.price,
    is_available: item.is_available,
    image_base64: item.image_base64 ?? '',
    raw_materials: (item.raw_materials ?? []).map((r) => ({ ...r })),
  })
  modalError.value = ''
  isModalOpen.value = true
}

function closeModal() { isModalOpen.value = false }

function addRawMaterial()           { draft.raw_materials.push({ name: '', quantity: '' }) }
function removeRawMaterial(i: number) { draft.raw_materials.splice(i, 1) }

function onImageUpload(event: Event) {
  const file = (event.target as HTMLInputElement).files?.[0]
  if (!file) return
  const reader = new FileReader()
  reader.onload = (e) => {
    draft.image_base64 = (e.target?.result as string) ?? ''
  }
  reader.readAsDataURL(file)
}

async function saveItem() {
  if (!draft.name.trim())    { modalError.value = 'Name is required.';           return }
  if (draft.price <= 0)      { modalError.value = 'Price must be greater than 0.'; return }
  if (!restaurantId.value)   { modalError.value = 'Restaurant ID missing.';       return }

  modalError.value = ''
  saving.value = true

  const payload = {
    restaurant_id: restaurantId.value,
    name:          draft.name.trim(),
    description:   draft.description || null,
    price:         draft.price,
    is_available:  draft.is_available,
    image_base64:  draft.image_base64,
    raw_materials: draft.raw_materials.length ? draft.raw_materials : null,
  }

  try {
    if (draft.id) {
      // Update
      const { data } = await api.put<MenuItem>(`/manager/menu/${draft.id}`, payload)
      const idx = menuItems.value.findIndex((i) => i.id === draft.id)
      if (idx >= 0) menuItems.value[idx] = data
    } else {
      // Create
      const { data } = await api.post<MenuItem>('/manager/menu', payload)
      menuItems.value.push(data)
    }
    closeModal()
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } } }
    modalError.value = err?.response?.data?.detail ?? 'Failed to save.'
  } finally {
    saving.value = false
  }
}

async function confirmDelete() {
  if (!draft.id) return
  if (!confirm('Delete this dish? (soft-delete — row is kept in DB)')) return
  try {
    await api.delete(`/manager/menu/${draft.id}`)
    menuItems.value = menuItems.value.filter((i) => i.id !== draft.id)
    closeModal()
  } catch {
    modalError.value = 'Failed to delete.'
  }
}

onMounted(loadMenu)
</script>