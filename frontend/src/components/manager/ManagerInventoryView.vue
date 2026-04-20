<template>
    <div class="space-y-6">
  
      <!-- Summary cards -->
      <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div class="bg-white rounded-2xl border border-gray-200 p-4">
          <p class="text-xs text-gray-500">Total Items</p>
          <p class="text-2xl font-semibold text-gray-900 mt-1">{{ items.length }}</p>
        </div>
        <div class="bg-white rounded-2xl border border-gray-200 p-4">
          <p class="text-xs text-gray-500">Low Stock</p>
          <p class="text-2xl font-semibold text-amber-600 mt-1">{{ lowStockCount }}</p>
        </div>
        <div class="bg-white rounded-2xl border border-gray-200 p-4">
          <p class="text-xs text-gray-500">Total Quantity</p>
          <p class="text-2xl font-semibold text-emerald-600 mt-1">{{ totalQuantity }}</p>
        </div>
      </div>
  
      <!-- Add / Edit form -->
      <div class="bg-white rounded-2xl border border-gray-200 p-5">
        <h2 class="text-base font-semibold text-gray-900 mb-4">
          {{ editingId ? 'Edit Inventory Item' : 'Add Inventory Item' }}
        </h2>
        <form class="grid grid-cols-1 md:grid-cols-5 gap-3" @submit.prevent="save">
          <input v-model="form.item_name" type="text" placeholder="Item Name"
            class="field" required />
          <input v-model.number="form.quantity" type="number" min="0" placeholder="Quantity"
            class="field" required />
          <select v-model="form.unit" class="field bg-white" required>
            <option disabled value="">Unit</option>
            <option value="kg">kg</option>
            <option value="liter">liter</option>
            <option value="piece">piece</option>
          </select>
          <input v-model.number="form.reorder_level" type="number" min="0"
            placeholder="Reorder Level" class="field" />
          <button :disabled="saving"
            class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 disabled:opacity-60 transition">
            {{ saving ? 'Saving…' : editingId ? 'Save' : 'Add' }}
          </button>
          <div class="md:col-span-5 flex items-center gap-3">
            <button v-if="editingId" type="button" @click="cancelEdit"
              class="px-4 py-2 rounded-lg bg-gray-100 text-gray-700 text-sm font-medium hover:bg-gray-200 transition">
              Cancel
            </button>
            <span v-if="error"   class="text-sm text-red-600">{{ error }}</span>
            <span v-if="success" class="text-sm text-emerald-600">{{ success }}</span>
          </div>
        </form>
      </div>
  
      <!-- Inventory table -->
      <div class="bg-white rounded-2xl border border-gray-200">
        <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
          <div>
            <h2 class="text-base font-semibold text-gray-900">Inventory Items</h2>
            <p class="text-sm text-gray-500">Track stock levels and reorder points</p>
          </div>
          <button @click="load"
            class="text-xs text-indigo-600 hover:text-indigo-800 font-medium">Refresh</button>
        </div>
  
        <div v-if="loading" class="p-8 text-center text-gray-400">Loading inventory…</div>
        <div v-else class="overflow-x-auto">
          <table class="min-w-full text-sm">
            <thead class="bg-gray-50 text-gray-600">
              <tr>
                <th class="text-left font-medium px-5 py-3">Item</th>
                <th class="text-right font-medium px-5 py-3">Quantity</th>
                <th class="text-left font-medium px-5 py-3">Unit</th>
                <th class="text-right font-medium px-5 py-3">Reorder</th>
                <th class="text-left font-medium px-5 py-3">Status</th>
                <th class="text-left font-medium px-5 py-3">Updated</th>
                <th class="text-right font-medium px-5 py-3">Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in items" :key="item.id"
                class="border-t border-gray-100 hover:bg-gray-50">
                <td class="px-5 py-3 font-medium text-gray-900">{{ item.item_name }}</td>
                <td class="px-5 py-3 text-right text-gray-700">{{ item.quantity }}</td>
                <td class="px-5 py-3 text-gray-700">{{ item.unit }}</td>
                <td class="px-5 py-3 text-right text-gray-700">{{ item.reorder_level ?? '—' }}</td>
                <td class="px-5 py-3">
                  <span class="inline-flex px-2.5 py-1 rounded-full text-xs font-medium"
                    :class="isLow(item)
                      ? 'bg-red-50 text-red-700 border border-red-200'
                      : 'bg-green-50 text-green-700 border border-green-200'">
                    {{ isLow(item) ? 'Low Stock' : 'In Stock' }}
                  </span>
                </td>
                <td class="px-5 py-3 text-gray-500 text-xs">
                  {{ item.last_updated ? fmtDate(item.last_updated) : '—' }}
                </td>
                <td class="px-5 py-3 text-right">
                  <div class="inline-flex gap-2">
                    <button @click="beginEdit(item)"
                      class="px-3 py-1.5 rounded-lg border border-gray-200 text-xs font-medium text-gray-700 hover:bg-gray-50 transition">
                      Edit
                    </button>
                    <button @click="remove(item)" :disabled="actionId === item.id"
                      class="px-3 py-1.5 rounded-lg bg-red-50 text-red-700 border border-red-200 text-xs font-medium hover:bg-red-100 disabled:opacity-60 transition">
                      Delete
                    </button>
                  </div>
                </td>
              </tr>
              <tr v-if="items.length === 0">
                <td colspan="7" class="px-5 py-8 text-center text-gray-400">No inventory items yet</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
  
    </div>
  </template>
  
  <script setup lang="ts">
  import { ref, computed, reactive, onMounted } from 'vue'
  import { api } from '../../composables/useApi'
  
  const props = defineProps<{ restaurantId: string }>()
  
  // ── Types ─────────────────────────────────────────────────────────────────────
  type InventoryItem = {
    id: string
    restaurant_id: string
    item_name: string
    quantity: number
    unit: string
    reorder_level: number | null
    last_updated: string | null
  }
  
  // ── State ─────────────────────────────────────────────────────────────────────
  const items    = ref<InventoryItem[]>([])
  const loading  = ref(false)
  const saving   = ref(false)
  const editingId = ref<string | null>(null)
  const actionId = ref('')
  const error    = ref('')
  const success  = ref('')
  
  const form = reactive({
    item_name:     '',
    quantity:      0,
    unit:          '',
    reorder_level: null as number | null,
  })
  
  // ── Computed ──────────────────────────────────────────────────────────────────
  const lowStockCount  = computed(() => items.value.filter(isLow).length)
  const totalQuantity  = computed(() => items.value.reduce((s, i) => s + Number(i.quantity), 0))
  
  function isLow(item: InventoryItem) {
    return item.reorder_level !== null && item.quantity <= item.reorder_level
  }
  
  function fmtDate(d: string) {
    return new Date(d).toLocaleString('en-IN', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' })
  }
  
  function normaliseUnit(v: string) {
    const u = v.trim().toLowerCase()
    if (['ltr', 'l', 'litre'].includes(u)) return 'liter'
    if (['pcs', 'pc', 'pieces'].includes(u)) return 'piece'
    return u
  }
  
  // ── Load ──────────────────────────────────────────────────────────────────────
  async function load() {
    if (!props.restaurantId) return
    loading.value = true
    error.value   = ''
    try {
      const { data } = await api.get<InventoryItem[]>('/manager/inventory', {
        params: { restaurant_id: props.restaurantId },
      })
      items.value = data
    } catch (e: unknown) {
      const err = e as { response?: { data?: { detail?: string } } }
      error.value = err?.response?.data?.detail ?? 'Failed to load inventory.'
    } finally {
      loading.value = false
    }
  }
  
  // ── Save (create or update) ───────────────────────────────────────────────────
  async function save() {
    error.value   = ''
    success.value = ''
  
    const unit = normaliseUnit(form.unit)
    if (!form.item_name.trim() || !unit) {
      error.value = 'Item name and unit are required.'
      return
    }
    if (form.quantity < 0) { error.value = 'Quantity cannot be negative.'; return }
  
    saving.value = true
    const payload = {
      item_name:     form.item_name.trim(),
      quantity:      Number(form.quantity),
      unit,
      reorder_level: form.reorder_level ?? null,
    }
  
    try {
      if (editingId.value) {
        await api.put(`/manager/inventory/${editingId.value}`, payload)
        success.value = '✅ Item updated'
      } else {
        await api.post('/manager/inventory', {
          restaurant_id: props.restaurantId,
          ...payload,
        })
        success.value = '✅ Item added'
      }
      cancelEdit()
      await load()
    } catch (e: unknown) {
      const err = e as { response?: { data?: { detail?: string } } }
      error.value = err?.response?.data?.detail ?? 'Failed to save item.'
    } finally {
      saving.value = false
    }
  }
  
  // ── Edit / Cancel ─────────────────────────────────────────────────────────────
  function beginEdit(item: InventoryItem) {
    editingId.value = item.id
    error.value     = ''
    success.value   = ''
    Object.assign(form, {
      item_name:     item.item_name,
      quantity:      item.quantity,
      unit:          item.unit,
      reorder_level: item.reorder_level,
    })
  }
  
  function cancelEdit() {
    editingId.value = null
    Object.assign(form, { item_name: '', quantity: 0, unit: '', reorder_level: null })
  }
  
  // ── Delete ────────────────────────────────────────────────────────────────────
  async function remove(item: InventoryItem) {
    if (!confirm(`Delete "${item.item_name}"?`)) return
    actionId.value = item.id
    try {
      await api.delete(`/manager/inventory/${item.id}`)
      items.value = items.value.filter((x) => x.id !== item.id)
      if (editingId.value === item.id) cancelEdit()
      success.value = '✅ Item deleted'
    } catch {
      error.value = 'Failed to delete item.'
    } finally {
      actionId.value = ''
    }
  }
  
  onMounted(load)
  </script>
  
  <style scoped>
  .field {
    @apply px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200;
  }
  </style>