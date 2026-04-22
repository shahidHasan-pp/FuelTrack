import { useEffect, useState } from 'react'
import api from '../services/api'

export const usePumps = (lat, lng, radiusKm = 5) => {
  const [pumps, setPumps] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    if (!lat || !lng) return
    const run = async () => {
      try {
        setLoading(true)
        const res = await api.get('/pumps/nearby', { params: { lat, lng, radius_km: radiusKm } })
        setPumps(res.data.data || [])
      } catch (e) {
        setError(e.message)
      } finally {
        setLoading(false)
      }
    }
    run()
  }, [lat, lng, radiusKm])

  return { pumps, loading, error }
}
