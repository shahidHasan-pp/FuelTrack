import axios from 'axios'
import { useAuthStore } from '../store/authStore'

const inferredApiBase = `${window.location.protocol}//${window.location.hostname}:8001/api/v1`
const BASE_URL = import.meta.env.VITE_API_URL || inferredApiBase

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 15000
})

const openOfflineDB = () =>
  new Promise((resolve, reject) => {
    const req = indexedDB.open('fueltrack-db', 1)
    req.onupgradeneeded = () => {
      req.result.createObjectStore('offlineReports', { keyPath: 'id', autoIncrement: true })
    }
    req.onsuccess = () => resolve(req.result)
    req.onerror = () => reject(req.error)
  })

export const queueOfflineReport = async (payload) => {
  const db = await openOfflineDB()
  const tx = db.transaction('offlineReports', 'readwrite')
  tx.objectStore('offlineReports').add({ ...payload, queuedAt: Date.now() })
  return tx.done
}

export const flushOfflineReports = async () => {
  if (!navigator.onLine) return
  const db = await openOfflineDB()
  const tx = db.transaction('offlineReports', 'readwrite')
  const store = tx.objectStore('offlineReports')
  const req = store.getAll()
  req.onsuccess = async () => {
    for (const item of req.result) {
      try {
        const formData = new FormData()
        Object.entries(item.fields || {}).forEach(([k, v]) => formData.append(k, v))
        if (item.photo) formData.append('photo', item.photo)
        await api.post('/reports/verify', formData, { headers: { 'Content-Type': 'multipart/form-data' } })
        store.delete(item.id)
      } catch {
        // Keep item queued for next retry.
      }
    }
  }
}

api.interceptors.request.use((config) => {
  const token = useAuthStore.getState().accessToken
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true
      const refreshToken = useAuthStore.getState().refreshToken
      if (!refreshToken) {
        useAuthStore.getState().clearAuth()
        return Promise.reject(error)
      }
      try {
        const res = await axios.post(`${BASE_URL}/auth/refresh`, { refresh_token: refreshToken })
        useAuthStore.getState().setTokens({ access_token: res.data.data.access_token })
        original.headers.Authorization = `Bearer ${res.data.data.access_token}`
        return api(original)
      } catch (refreshError) {
        useAuthStore.getState().clearAuth()
        return Promise.reject(refreshError)
      }
    }
    return Promise.reject(error)
  }
)

export default api
