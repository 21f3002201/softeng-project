<template>
  <div class="min-h-screen flex items-center justify-center bg-gray-100">
    <div class="bg-white p-10 rounded-2xl shadow-lg w-[420px]">
      <h1 class="text-3xl font-semibold text-center mb-2">RestroOps</h1>
      <p class="text-sm text-gray-500 text-center mb-6">Restaurant Staff Login</p>

      <form @submit.prevent="handleLogin" class="space-y-4">
        <div>
          <label class="block text-sm text-gray-600 mb-1">Email</label>
          <input v-model="email" type="email" autocomplete="email"
            class="w-full border rounded-lg px-3 py-2 focus:ring-2 focus:ring-indigo-500 focus:outline-none" />
        </div>
        <div>
          <label class="block text-sm text-gray-600 mb-1">Password</label>
          <input v-model="password" type="password" autocomplete="current-password"
            class="w-full border rounded-lg px-3 py-2 focus:ring-2 focus:ring-indigo-500 focus:outline-none" />
        </div>
        <button type="submit" :disabled="loading"
          class="w-full bg-indigo-600 text-white py-2 rounded-lg hover:bg-indigo-700 disabled:opacity-60 transition">
          {{ loading ? 'Logging in…' : 'Login' }}
        </button>
        <p v-if="error" class="text-red-500 text-sm text-center">{{ error }}</p>
      </form>

      <div class="flex items-center my-6">
        <div class="flex-grow border-t"></div>
        <span class="mx-3 text-xs text-gray-400">or</span>
        <div class="flex-grow border-t"></div>
      </div>

      <div class="text-center">
        <p class="text-sm text-gray-500 mb-2">Customer Ordering Demo</p>
        <button @click="router.push('/customer/scan')"
          class="text-indigo-600 hover:text-indigo-800 text-sm font-medium">
          Open QR Scan Page
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { api } from '../composables/useApi'

const router = useRouter()
const auth   = useAuthStore()

const email    = ref('')
const password = ref('')
const error    = ref('')
const loading  = ref(false)

// Maps every role the backend can return → frontend route name
const ROLE_ROUTES: Record<string, string> = {
  'admin':      'admin',
  'manager':    'manager',
  'wait_staff': 'waiter',   // ← exact string the DB/backend returns
  'kitchen_staff': 'kitchen',
  'biller': 'billing',
}

async function handleLogin() {
  error.value   = ''
  loading.value = true

  try {
    const { data } = await api.post('/login', {
      email:    email.value,
      password: password.value,
    })

    // Log so you can see the exact role string in the browser console
    console.log('[Login] response:', data)

    const role: string = data.role ?? ''
    const route = ROLE_ROUTES[role]

    if (!route) {
      error.value = `Unknown role "${role}". Contact support.`
      return
    }

    // Store auth state
    auth.setAuth(role as 'admin' | 'manager' | 'wait_staff' | 'kitchen_staff' | 'biller', data.user_id, data.name)

    if (data.restaurant_id) {
      localStorage.setItem('restaurant_id', data.restaurant_id)
    } else {
      localStorage.removeItem('restaurant_id')
    }

    // Navigate to the correct dashboard
    await router.push({ name: route })

  } catch (err: unknown) {
    const e = err as { response?: { data?: { detail?: string } } }
    error.value = e?.response?.data?.detail ?? 'Invalid credentials'
  } finally {
    loading.value = false
  }
}
</script>