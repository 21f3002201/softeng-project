import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { api } from '../composables/useApi'
import router from '../router'

export type UserRole = 'admin' | 'manager' | null

export const useAuthStore = defineStore('auth', () => {
  const role    = ref<UserRole>((localStorage.getItem('role') as UserRole) ?? null)
  const userId  = ref<string | null>(localStorage.getItem('userId'))

  const isAdmin   = computed(() => role.value === 'admin')
  const isManager = computed(() => role.value === 'manager')
  const isLoggedIn = computed(() => role.value !== null)

  function setAuth(newRole: UserRole, newUserId?: string) {
    role.value = newRole
    if (newRole) localStorage.setItem('role', newRole)
    else localStorage.removeItem('role')

    if (newUserId) {
      userId.value = newUserId
      localStorage.setItem('userId', newUserId)
    }
  }

  async function logout() {
    try {
      // Tell backend to clear the httpOnly cookie
      await api.post('/logout')
    } catch {
      // Even if the request fails, clear frontend state
    } finally {
      // Clear all localStorage keys
      localStorage.clear()

      // Reset store state
      role.value   = null
      userId.value = null

      // Redirect to login
      router.push('/login')
    }
  }

  return { role, userId, isAdmin, isManager, isLoggedIn, setAuth, logout }
})