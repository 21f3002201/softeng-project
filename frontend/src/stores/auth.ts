import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export type UserRole = 'admin' | 'manager' | null

export const useAuthStore = defineStore('auth', () => {
  const role = ref<UserRole>((localStorage.getItem('role') as UserRole) ?? null)
  const userId = ref<string | null>(localStorage.getItem('userId'))

  const isAdmin = computed(() => role.value === 'admin')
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

  function clearAuth() {
    role.value = null
    userId.value = null
    localStorage.removeItem('role')
    localStorage.removeItem('userId')
  }

  return { role, userId, isAdmin, isManager, isLoggedIn, setAuth, clearAuth }
})