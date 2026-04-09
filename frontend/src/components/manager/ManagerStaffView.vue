<template>
  <div class="space-y-6">

    <!-- Create Staff -->
    <section class="bg-white border border-slate-200 rounded-xl p-5">
      <h2 class="text-lg font-semibold text-slate-900 mb-4">Create Staff</h2>
      <form class="grid grid-cols-1 md:grid-cols-3 gap-3" @submit.prevent="createUser">
        <input v-model="form.name"     type="text"     placeholder="Name"     class="field" required />
        <input v-model="form.email"    type="email"    placeholder="Email"    class="field" required />
        <input v-model="form.password" type="password" placeholder="Password" class="field" required />
        <input v-model="form.ph_no"    type="text"     placeholder="Phone"    class="field" required />
        <input v-model="form.address"  type="text"     placeholder="Address"  class="field" required />
        <input v-model="form.city"     type="text"     placeholder="City"     class="field" required />
        <input v-model="form.state"    type="text"     placeholder="State"    class="field" required />
        <input v-model.number="form.pincode" type="number" placeholder="Pincode" class="field" required />
        <input v-model.number="form.salary" type="number" min="0" placeholder="Salary (₹)" class="field" required />
        <input v-model="form.hire_date" type="date" class="field" required />
        <select v-model="form.role_id" class="field" required>
          <option disabled value="">Select Role</option>
          <option v-for="role in staffRoles" :key="role.id" :value="role.id">{{ role.name }}</option>
        </select>

        <div class="md:col-span-3 flex items-center gap-3">
          <button :disabled="saving"
            class="px-4 py-2 rounded-lg bg-indigo-600 text-white font-medium hover:bg-indigo-700 disabled:opacity-60 transition">
            {{ saving ? 'Creating…' : 'Create Staff' }}
          </button>
          <span v-if="message" class="text-sm text-emerald-700">{{ message }}</span>
          <span v-if="error"   class="text-sm text-rose-700">{{ error }}</span>
        </div>
      </form>
    </section>

    <!-- Staff List -->
    <section class="bg-white border border-slate-200 rounded-xl">
      <div class="px-5 py-4 border-b border-slate-200 flex items-center justify-between">
        <h2 class="text-lg font-semibold text-slate-900">Staff List</h2>
        <button @click="loadData"
          class="text-sm px-3 py-1.5 rounded-lg border border-slate-300 hover:bg-slate-50 transition">
          Refresh
        </button>
      </div>

      <div v-if="loading" class="p-8 text-center text-slate-400">Loading…</div>
      <div v-else class="overflow-x-auto">
        <table class="min-w-full text-sm">
          <thead class="bg-slate-50 text-slate-600">
            <tr>
              <th class="px-4 py-3 text-left font-medium">Name</th>
              <th class="px-4 py-3 text-left font-medium">Email</th>
              <th class="px-4 py-3 text-left font-medium">Role</th>
              <th class="px-4 py-3 text-left font-medium">Status</th>
              <th class="px-4 py-3 text-left font-medium">Blocked</th>
              <th class="px-4 py-3 text-right font-medium">Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="user in users" :key="user.id" class="border-t border-slate-100 hover:bg-slate-50">
              <td class="px-4 py-3 font-medium text-slate-900">{{ user.name }}</td>
              <td class="px-4 py-3 text-slate-600">{{ user.email }}</td>
              <td class="px-4 py-3 text-slate-600">{{ roleName(user.role_id) }}</td>
              <td class="px-4 py-3">
                <span class="inline-flex px-2.5 py-1 rounded-full text-xs font-medium"
                  :class="user.status === 'active'
                    ? 'bg-green-50 text-green-700 border border-green-200'
                    : 'bg-gray-100 text-gray-500 border border-gray-200'">
                  {{ user.status || 'active' }}
                </span>
              </td>
              <td class="px-4 py-3 text-slate-600">{{ user.blocked ? 'Yes' : 'No' }}</td>
              <td class="px-4 py-3 text-right space-x-2">
                <button @click="toggleBlock(user.id, !user.blocked)"
                  class="px-2.5 py-1.5 text-xs rounded border border-slate-300 hover:bg-slate-50 transition">
                  {{ user.blocked ? 'Unblock' : 'Block' }}
                </button>
                <button @click="removeUser(user.id)"
                  class="px-2.5 py-1.5 text-xs rounded bg-rose-600 text-white hover:bg-rose-700 transition">
                  Delete
                </button>
              </td>
            </tr>
            <tr v-if="users.length === 0">
              <td colspan="6" class="px-4 py-8 text-center text-slate-400">No staff found</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { api } from '../../composables/useApi'

// ── Types ─────────────────────────────────────────────────────────────────────
type Role = { id: string; name: string }
type StaffUser = {
  id: string; name: string; email: string; ph_no: string
  blocked: boolean; status: string | null; is_deleted: boolean | null
  role_id: string | null; restaurant_id: string | null
}

// ── State ─────────────────────────────────────────────────────────────────────
const users   = ref<StaffUser[]>([])
const roles   = ref<Role[]>([])
const saving  = ref(false)
const loading = ref(false)
const message = ref('')
const error   = ref('')

const restaurantId = localStorage.getItem('restaurant_id') ?? ''

const form = reactive({
  name: '', ph_no: '', email: '', password: '',
  address: '', city: '', state: '', pincode: 0,
  salary: 0, hire_date: '', role_id: '',
})

// Exclude admin from the role dropdown
const staffRoles = computed(() => roles.value.filter((r) => r.name !== 'admin'))

function roleName(roleId: string | null): string {
  if (!roleId) return '—'
  return roles.value.find((r) => r.id === roleId)?.name ?? roleId.slice(0, 8)
}

function resetMessages() { message.value = ''; error.value = '' }

// ── Load ──────────────────────────────────────────────────────────────────────
async function loadData() {
  resetMessages()
  loading.value = true
  try {
    const [usersRes, rolesRes] = await Promise.all([
      api.get<StaffUser[]>('/manager/users'),
      api.get<Role[]>('/manager/roles'),
    ])
    users.value = usersRes.data.filter((u) => !u.is_deleted)
    roles.value = rolesRes.data
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Failed to load data'
  } finally {
    loading.value = false
  }
}

// ── Create ────────────────────────────────────────────────────────────────────
async function createUser() {
  resetMessages()
  saving.value = true
  try {
    await api.post('/manager/users/create', {
      ...form,
      blocked: false,
      status: 'active',
      restaurant_id: restaurantId || null,
    })
    message.value = '✅ Staff created successfully'
    Object.assign(form, { name: '', ph_no: '', email: '', password: '', address: '', city: '', state: '', pincode: 0, salary: 0, hire_date: '', role_id: '' })
    await loadData()
  } catch (err: unknown) {
    const e = err as { response?: { data?: { detail?: string } } }
    error.value = e?.response?.data?.detail ?? (err instanceof Error ? err.message : 'Failed to create staff')
  } finally {
    saving.value = false
  }
}

// ── Block / Unblock ───────────────────────────────────────────────────────────
async function toggleBlock(userId: string, blocked: boolean) {
  resetMessages()
  try {
    await api.patch(`/manager/users/${userId}/block?blocked=${blocked}`)
    message.value = blocked ? 'User blocked' : 'User unblocked'
    await loadData()
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Failed to update block status'
  }
}

// ── Delete ────────────────────────────────────────────────────────────────────
async function removeUser(userId: string) {
  if (!confirm('Delete this staff member?')) return
  resetMessages()
  try {
    await api.delete(`/manager/users/${userId}`)
    message.value = 'User deleted'
    await loadData()
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Failed to delete user'
  }
}

onMounted(loadData)
</script>

<style scoped>
.field {
  @apply px-3 py-2 rounded-lg border border-slate-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200;
}
</style>