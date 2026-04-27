import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' }
})

// Inject stored token on each request
api.interceptors.request.use((config) => {
  const stored = JSON.parse(localStorage.getItem('skillforge-auth') || '{}')
  const token = stored?.state?.token
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export default api