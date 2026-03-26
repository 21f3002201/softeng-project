<template>
  <div class="min-h-screen flex items-center justify-center bg-gray-100">

    <div class="bg-white p-10 rounded-2xl shadow-lg w-[420px]">

      <h1 class="text-3xl font-semibold text-center mb-2">
        RestroOps
      </h1>

      <p class="text-sm text-gray-500 text-center mb-6">
        Restaurant Staff Login
      </p>

      <form @submit.prevent="handleLogin" class="space-y-4">

        <div>
          <label class="block text-sm text-gray-600 mb-1">
            Email
          </label>
          <input
            v-model="email"
            type="email"
            class="w-full border rounded-lg px-3 py-2 focus:ring-2 focus:ring-indigo-500"
          />
        </div>

        <div>
          <label class="block text-sm text-gray-600 mb-1">
            Password
          </label>
          <input
            v-model="password"
            type="password"
            class="w-full border rounded-lg px-3 py-2 focus:ring-2 focus:ring-indigo-500"
          />
        </div>

        <button
          type="submit"
          :disabled="isLoading"
          class="w-full bg-indigo-600 text-white py-2 rounded-lg hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {{ isLoading ? 'Logging in...' : 'Login' }}
        </button>

        <p v-if="error" class="text-red-500 text-sm text-center">
          {{ error }}
        </p>

      </form>

      <!-- Divider -->
      <div class="flex items-center my-6">
        <div class="flex-grow border-t"></div>
        <span class="mx-3 text-xs text-gray-400">or</span>
        <div class="flex-grow border-t"></div>
      </div>

      <!-- Customer QR Demo -->
      <div class="text-center">
        <p class="text-sm text-gray-500 mb-2">
          Customer Ordering Demo
        </p>

        <button
          @click="goToCustomerQR"
          class="text-indigo-600 hover:text-indigo-800 text-sm font-medium"
        >
          Open QR Scan Page
        </button>
      </div>

    </div>

  </div>
</template>

<script setup lang="ts">
import { ref } from "vue"
import { useRouter } from "vue-router"
import { ApiError } from "../lib/http"
import { login, routeForRole } from "../services/auth"

const router = useRouter()

const email = ref("")
const password = ref("")
const error = ref("")
const isLoading = ref(false)

async function handleLogin() {
  error.value = ""
  isLoading.value = true

  try {
    const data = await login(email.value, password.value)
    router.push(routeForRole(data.user.role))
  } catch (err) {
    if (err instanceof ApiError) {
      error.value = err.message || "Invalid email or password"
    } else {
      error.value = "Login failed. Please check your connection."
    }
  } finally {
    isLoading.value = false
  }
}

function goToCustomerQR() {
  router.push("/customer/scan")
}
</script>