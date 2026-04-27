import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import api from '../utils/api'

const useAuthStore = create(
  persist(
    (set, get) => ({
      token: null,
      user: null,

      login: async (email, password) => {
        const res = await api.post('/auth/login', { email, password })
        const { access_token } = res.data
        set({ token: access_token })
        api.defaults.headers.common['Authorization'] = `Bearer ${access_token}`
        const userRes = await api.get('/users/me')
        set({ user: userRes.data })
        return userRes.data
      },

      register: async (email, username, password, full_name) => {
        await api.post('/auth/register', { email, username, password, full_name })
      },

      logout: () => {
        set({ token: null, user: null })
        delete api.defaults.headers.common['Authorization']
      },

      refreshUser: async () => {
        try {
          const token = get().token
          if (!token) return
          api.defaults.headers.common['Authorization'] = `Bearer ${token}`
          const res = await api.get('/users/me')
          set({ user: res.data })
        } catch {
          set({ token: null, user: null })
        }
      },

      updateUser: (user) => set({ user }),
    }),
    {
      name: 'skillforge-auth',
      partialize: (state) => ({ token: state.token }),
    }
  )
)

export default useAuthStore