import { apiRequest } from '../lib/http'

export type UserRole = 'admin' | 'manager' | 'kitchen_staff' | 'biller' | 'customer'

export type LoginResponse = {
  message: string
  user: {
    id: string
    email: string
    name: string
    role: UserRole
  }
}

export type SessionUser = LoginResponse['user']

const STORAGE_KEYS = {
  role: 'user_role',
  email: 'user_email',
  name: 'user_name'
}

export function routeForRole(role: UserRole): string {
  const roleMap: Record<UserRole, string> = {
    admin: '/admin',
    manager: '/manager',
    kitchen_staff: '/kitchen',
    biller: '/billing',
    customer: '/'
  }

  return roleMap[role] || '/'
}

export function clearSession(): void {
  localStorage.removeItem(STORAGE_KEYS.role)
  localStorage.removeItem(STORAGE_KEYS.email)
  localStorage.removeItem(STORAGE_KEYS.name)
}

export function setSession(user: LoginResponse['user']): void {
  localStorage.setItem(STORAGE_KEYS.role, user.role)
  localStorage.setItem(STORAGE_KEYS.email, user.email)
  localStorage.setItem(STORAGE_KEYS.name, user.name)
}

export function getStoredRole(): UserRole | null {
  const role = localStorage.getItem(STORAGE_KEYS.role)
  return role as UserRole | null
}

export function hasRequiredRole(allowedRoles: UserRole[]): boolean {
  const role = getStoredRole()
  return !!role && allowedRoles.includes(role)
}

export async function login(email: string, password: string): Promise<LoginResponse> {
  const response = await apiRequest<LoginResponse>('/login', {
    method: 'POST',
    body: { email, password },
    suppressUnauthorizedHandler: true
  })

  setSession(response.user)
  return response
}

let restoreSessionPromise: Promise<UserRole | null> | null = null

export async function restoreSession(): Promise<UserRole | null> {
  const cachedRole = getStoredRole()
  if (cachedRole) {
    return cachedRole
  }

  if (restoreSessionPromise) {
    return restoreSessionPromise
  }

  restoreSessionPromise = (async () => {
    try {
      const user = await apiRequest<SessionUser>('/me', {
        method: 'GET',
        suppressUnauthorizedHandler: true
      })
      setSession(user)
      return user.role
    } catch {
      clearSession()
      return null
    } finally {
      restoreSessionPromise = null
    }
  })()

  return restoreSessionPromise
}

export async function logout(): Promise<void> {
  try {
    await apiRequest<{ message: string }>('/logout', { method: 'POST' })
  } catch {
  }
  clearSession()
}
