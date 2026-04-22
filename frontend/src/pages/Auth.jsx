import { useState } from 'react'
import api from '../services/api'
import { useAuthStore } from '../store/authStore'

export default function Auth() {
  const [displayName, setDisplayName] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const setTokens = useAuthStore((s) => s.setTokens)
  const setUser = useAuthStore((s) => s.setUser)

  const login = async () => {
    setError('')
    if (!displayName.trim()) {
      setError('Name is required')
      return
    }
    try {
      setLoading(true)
      const res = await api.post('/auth/enter', { display_name: displayName.trim() })
      setTokens(res.data.data)
      setUser(res.data.data.user || null)
      window.location.href = '/'
    } catch (e) {
      setError(e.response?.data?.message || 'Login failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="p-4">
      <h1 className="mb-4 text-xl font-bold">FuelTrack</h1>
      <input
        className="mb-3 w-full rounded-xl border p-3"
        value={displayName}
        onChange={(e) => setDisplayName(e.target.value)}
        placeholder="Your name"
      />
      {error ? <p className="mb-3 text-sm text-red-600">{error}</p> : null}
      <button onClick={login} disabled={loading} className="rounded-xl bg-primary px-4 py-2 text-white">
        {loading ? 'Entering...' : 'Enter'}
      </button>
    </div>
  )
}
