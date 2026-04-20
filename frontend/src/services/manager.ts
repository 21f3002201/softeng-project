import { apiRequest } from '../composables/useApi'

export type Role = {
  id: string
  name: string
}

export type ManagedUser = {
  id: string
  name: string
  ph_no: string
  email: string
  blocked: boolean
  address: string
  city: string
  state: string
  pincode: number
  created_at?: string | null
  is_deleted?: boolean | null
  salary?: number | null
  hire_date?: string | null
  status?: string | null
  restaurant_id?: string | null
  role_id?: string | null
}

export type CreateManagedUserPayload = {
  name: string
  ph_no: string
  email: string
  password: string
  blocked?: boolean
  address: string
  city: string
  state: string
  pincode: number
  salary?: number | null
  hire_date?: string | null
  status?: string | null
  restaurant_id?: string | null
  role_id?: string | null
}

export type UpdateManagedUserPayload = Partial<
  Pick<
    ManagedUser,
    'ph_no' | 'blocked' | 'address' | 'city' | 'state' | 'pincode' | 'salary' | 'hire_date' | 'status' | 'restaurant_id' | 'role_id'
  >
>

export async function fetchRoles(): Promise<Role[]> {
  return apiRequest<Role[]>('/manager/roles', { method: 'GET' })
}

export async function fetchManagedUsers(): Promise<ManagedUser[]> {
  return apiRequest<ManagedUser[]>('/manager/users', { method: 'GET' })
}

export async function createManagedUser(payload: CreateManagedUserPayload): Promise<ManagedUser> {
  return apiRequest<ManagedUser>('/manager/users/create', {
    method: 'POST',
    body: payload
  })
}

export async function updateManagedUser(userId: string, payload: UpdateManagedUserPayload): Promise<ManagedUser> {
  return apiRequest<ManagedUser>(`/manager/users/${userId}`, {
    method: 'PATCH',
    body: payload
  })
}

export async function setManagedUserBlock(userId: string, blocked: boolean): Promise<ManagedUser> {
  return apiRequest<ManagedUser>(`/manager/users/${userId}/block?blocked=${blocked}`, {
    method: 'PATCH'
  })
}

export async function deleteManagedUser(userId: string): Promise<{ message: string; user_id: string }> {
  return apiRequest<{ message: string; user_id: string }>(`/manager/users/${userId}`, {
    method: 'DELETE'
  })
}