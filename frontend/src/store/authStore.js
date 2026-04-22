import { create } from 'zustand'

const ACCESS_KEY = 'fueltrack_access_token'
const REFRESH_KEY = 'fueltrack_refresh_token'

export const useAuthStore = create((set) => ({
  user: null,
  accessToken: localStorage.getItem(ACCESS_KEY),
  refreshToken: localStorage.getItem(REFRESH_KEY),
  setTokens: ({ access_token, refresh_token }) => {
    if (access_token) localStorage.setItem(ACCESS_KEY, access_token)
    if (refresh_token) localStorage.setItem(REFRESH_KEY, refresh_token)
    set((state) => ({
      accessToken: access_token ?? state.accessToken,
      refreshToken: refresh_token ?? state.refreshToken
    }))
  },
  clearAuth: () => {
    localStorage.removeItem(ACCESS_KEY)
    localStorage.removeItem(REFRESH_KEY)
    set({ user: null, accessToken: null, refreshToken: null })
  },
  setUser: (user) => set({ user })
}))
