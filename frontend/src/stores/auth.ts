import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { api } from '../composables/useApi'
import router from '../router'


export type UserRole = 'admin' | 'manager' | 'wait_staff' | 'kitchen_staff' | 'biller' | null

export const useAuthStore = defineStore('auth', () => {
  const role    = ref<UserRole>((localStorage.getItem('role') as UserRole) ?? null)
  const userId  = ref<string | null>(localStorage.getItem('userId'))
  const name    = ref<string | null>(localStorage.getItem('name'))

  const isAdmin   = computed(() => role.value === 'admin')
  const isManager = computed(() => role.value === 'manager')
  const isWaiter  = computed(() => role.value === 'wait_staff')
  const isKitchen = computed(() => role.value === 'kitchen_staff')
  const isBiller  = computed(() => role.value === 'biller')
  const isLoggedIn = computed(() => role.value !== null)

  function setAuth(newRole: UserRole, newUserId?: string, newName?: string) {
    role.value = newRole
    if (newRole) localStorage.setItem('role', newRole)
    else localStorage.removeItem('role')

    if (newUserId) {
      userId.value = newUserId
      localStorage.setItem('userId', newUserId)
    }
    if (newName) {
      name.value = newName
      localStorage.setItem('name', newName)
    }
  }

  async function logout() {
    try {
      await api.post('/logout')
    } catch {
      // clear frontend regardless
    } finally {
      localStorage.clear()
      role.value   = null
      userId.value = null
      name.value   = null
      router.push('/login')
    }
  }

  return { role, userId, name, isAdmin, isManager, isWaiter, isKitchen, isBiller, isLoggedIn, setAuth, logout }
})