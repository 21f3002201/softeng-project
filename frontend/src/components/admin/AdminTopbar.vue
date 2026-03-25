<template>
  <header class="sticky top-0 z-30 bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between gap-4">
    <!-- Left: title + subtitle -->
    <div class="min-w-0">
      <h1 class="text-lg font-semibold text-gray-900 truncate">{{ title }}</h1>
      <p v-if="subtitle" class="text-xs text-gray-500 truncate">{{ subtitle }}</p>
    </div>

    <!-- Right: role badge + logout -->
    <div class="flex items-center gap-3 shrink-0">
      <!-- Role badge -->
      <span class="hidden sm:inline-flex items-center px-3 py-1 rounded-full text-xs font-medium"
        :class="isAdmin
          ? 'bg-indigo-50 text-indigo-700 border border-indigo-200'
          : 'bg-purple-50 text-purple-700 border border-purple-200'">
        {{ isAdmin ? '👑 Admin' : '🍽️ Manager' }}
      </span>

      <!-- Logout button -->
      <button
        @click="handleLogout"
        :disabled="loggingOut"
        class="inline-flex items-center gap-2 px-4 py-2 rounded-lg border border-red-200 text-sm font-medium text-red-600 hover:bg-red-50 hover:border-red-300 disabled:opacity-60 transition"
      >
        <!-- Spinner while logging out -->
        <svg v-if="loggingOut" class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" />
          <path class="opacity-75" fill="currentColor"
            d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
        </svg>
        <!-- Logout icon -->
        <svg v-else class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2"
          viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round"
            d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a2 2 0 01-2 2H5a2 2 0 01-2-2V7a2 2 0 012-2h6a2 2 0 012 2v1" />
        </svg>
        <span>{{ loggingOut ? 'Logging out…' : 'Logout' }}</span>
      </button>
    </div>
  </header>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useAuthStore } from '../../stores/auth'

defineProps<{
  title: string
  subtitle?: string
}>()

const auth       = useAuthStore()
const loggingOut = ref(false)
const isAdmin    = computed(() => auth.isAdmin)

async function handleLogout() {
  loggingOut.value = true
  await auth.logout()
  // router.push('/login') is handled inside auth.logout()
}
</script>