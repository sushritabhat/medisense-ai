/// <reference types="vite/client" />
import axios from 'axios'

const viteApiUrl = (import.meta as unknown as { env?: { VITE_API_URL?: string } }).env?.VITE_API_URL
const apiBase = viteApiUrl
  ? `${viteApiUrl.replace(/\/$/, '')}/api`
  : '/api'

const api = axios.create({
  baseURL: apiBase,
  headers: { 'Content-Type': 'application/json' },
})

// Attach JWT token to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('medisense_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// Handle 401 globally
api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('medisense_token')
      localStorage.removeItem('medisense_user')
      window.location.href = '/login'
    }
    return Promise.reject(err)
  }
)

export default api
