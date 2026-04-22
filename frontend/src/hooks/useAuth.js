import { useMemo } from 'react'
import { useAuthStore } from '../store/authStore'

export const useAuth = () => {
  const accessToken = useAuthStore((s) => s.accessToken)
  const refreshToken = useAuthStore((s) => s.refreshToken)
  const setTokens = useAuthStore((s) => s.setTokens)
  const clearAuth = useAuthStore((s) => s.clearAuth)

  return useMemo(
    () => ({
      isAuthenticated: Boolean(accessToken),
      accessToken,
      refreshToken,
      setTokens,
      clearAuth
    }),
    [accessToken, refreshToken, setTokens, clearAuth]
  )
}
