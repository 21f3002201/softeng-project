// src/composables/useApi.ts
// Central axios instance — cookie is sent automatically (withCredentials: true)
import axios from 'axios'

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? 'http://localhost:8000',
  withCredentials: true, // sends the httpOnly cookie on every request
})

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('role')
      localStorage.removeItem('userId')
      window.location.href = '/login'
    }
    return Promise.reject(err)
  }
)

// Wrapper to return data directly
export async function apiRequest<T>(url: string, config?: any): Promise<T> {
  const requestConfig = { ...config }
  if (requestConfig.body !== undefined) {
    requestConfig.data = requestConfig.body
    delete requestConfig.body
  }

  const response = await api(url, requestConfig)
  return response.data
}