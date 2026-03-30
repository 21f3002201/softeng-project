<template>
  <div class="min-h-screen bg-slate-50">
    <header class="bg-white border-b border-slate-200">
      <div class="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
        <div>
          <h1 class="text-2xl font-bold text-slate-900">Manager Panel</h1>
          <p class="text-sm text-slate-500">Staff management and account control</p>
        </div>
        <button
          @click="handleLogout"
          class="px-4 py-2 rounded-lg bg-rose-600 text-white font-medium hover:bg-rose-700 transition"
        >
          Logout
        </button>
      </div>
    </header>

    <main class="max-w-7xl mx-auto px-6 py-6 space-y-6">
      <section class="bg-white border border-slate-200 rounded-xl p-5">
        <h2 class="text-lg font-semibold text-slate-900 mb-4">Create Staff</h2>
        <form class="grid grid-cols-1 md:grid-cols-3 gap-3" @submit.prevent="createUser">
          <input v-model="form.name" type="text" placeholder="Name" class="field" required />
          <input v-model="form.email" type="email" placeholder="Email" class="field" required />
          <input v-model="form.password" type="password" placeholder="Password" class="field" required />
          <input v-model="form.ph_no" type="text" placeholder="Phone" class="field" required />
          <input v-model="form.address" type="text" placeholder="Address" class="field" required />
          <input v-model="form.city" type="text" placeholder="City" class="field" required />
          <input v-model="form.state" type="text" placeholder="State" class="field" required />
          <input v-model.number="form.pincode" type="number" placeholder="Pincode" class="field" required />
          <select v-model="form.role_id" class="field" required>
            <option disabled value="">Select Role</option>
            <option v-for="role in staffRoles" :key="role.id" :value="role.id">{{ role.name }}</option>
          </select>

          <div class="md:col-span-3 flex items-center gap-3">
            <button :disabled="saving" class="px-4 py-2 rounded-lg bg-indigo-600 text-white font-medium hover:bg-indigo-700 disabled:opacity-60">
              {{ saving ? 'Creating...' : 'Create Staff' }}
            </button>
            <span v-if="message" class="text-sm text-emerald-700">{{ message }}</span>
            <span v-if="error" class="text-sm text-rose-700">{{ error }}</span>
          </div>
        </form>
      </section>

      <section class="bg-white border border-slate-200 rounded-xl">
        <div class="px-5 py-4 border-b border-slate-200 flex items-center justify-between">
          <h2 class="text-lg font-semibold text-slate-900">Staff List</h2>
          <button @click="loadData" class="text-sm px-3 py-1.5 rounded-lg border border-slate-300 hover:bg-slate-50">Refresh</button>
        </div>

        <div class="overflow-x-auto">
          <table class="min-w-full text-sm">
            <thead class="bg-slate-50 text-slate-600">
              <tr>
                <th class="px-4 py-3 text-left font-medium">Name</th>
                <th class="px-4 py-3 text-left font-medium">Email</th>
                <th class="px-4 py-3 text-left font-medium">Status</th>
                <th class="px-4 py-3 text-left font-medium">Blocked</th>
                <th class="px-4 py-3 text-right font-medium">Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="user in users" :key="user.id" class="border-t border-slate-100">
                <td class="px-4 py-3 text-slate-900 font-medium">{{ user.name }}</td>
                <td class="px-4 py-3 text-slate-700">{{ user.email }}</td>
                <td class="px-4 py-3 text-slate-700">{{ user.status || 'active' }}</td>
                <td class="px-4 py-3 text-slate-700">{{ user.blocked ? 'Yes' : 'No' }}</td>
                <td class="px-4 py-3 text-right space-x-2">
                  <button
                    @click="toggleBlock(user.id, !user.blocked)"
                    class="px-2.5 py-1.5 text-xs rounded border border-slate-300 hover:bg-slate-50"
                  >
                    {{ user.blocked ? 'Unblock' : 'Block' }}
                  </button>
                  <button
                    @click="removeUser(user.id)"
                    class="px-2.5 py-1.5 text-xs rounded bg-rose-600 text-white hover:bg-rose-700"
                  >
                    Delete
                  </button>
                </td>
              </tr>

              <tr v-if="users.length === 0">
                <td colspan="5" class="px-4 py-6 text-center text-slate-500">No staff found</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { logout } from '../../services/auth'
import {
  createManagedUser,
  deleteManagedUser,
  fetchManagedUsers,
  fetchRoles,
  setManagedUserBlock,
  type ManagedUser,
  type Role
} from '../../services/manager'

const router = useRouter()
const users = ref<ManagedUser[]>([])
const roles = ref<Role[]>([])
const saving = ref(false)
const message = ref('')
const error = ref('')

const form = reactive({
  name: '',
  ph_no: '',
  email: '',
  password: '',
  address: '',
  city: '',
  state: '',
  pincode: 0,
  role_id: ''
})

const staffRoles = computed(() => roles.value.filter((role) => role.name !== 'admin'))

function resetMessages() {
  message.value = ''
  error.value = ''
}

async function loadData() {
  resetMessages()
  try {
    const [allUsers, allRoles] = await Promise.all([fetchManagedUsers(), fetchRoles()])
    users.value = allUsers.filter((user) => !user.is_deleted)
    roles.value = allRoles
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Failed to load data'
  }
}

async function createUser() {
  resetMessages()
  saving.value = true
  try {
    await createManagedUser({
      ...form,
      blocked: false,
      status: 'active'
    })
    message.value = 'Staff created'
    Object.assign(form, {
      name: '',
      ph_no: '',
      email: '',
      password: '',
      address: '',
      city: '',
      state: '',
      pincode: 0,
      role_id: ''
    })
    await loadData()
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Failed to create staff'
  } finally {
    saving.value = false
  }
}

async function toggleBlock(userId: string, blocked: boolean) {
  resetMessages()
  try {
    await setManagedUserBlock(userId, blocked)
    message.value = blocked ? 'User blocked' : 'User unblocked'
    await loadData()
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Failed to update block status'
  }
}

async function removeUser(userId: string) {
  resetMessages()
  try {
    await deleteManagedUser(userId)
    message.value = 'User deleted'
    await loadData()
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Failed to delete user'
  }
}

async function handleLogout() {
  await logout()
  router.push('/login')
}

onMounted(loadData)
</script>

<style scoped>
.field {
  @apply px-3 py-2 rounded-lg border border-slate-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200;
}
</style>
