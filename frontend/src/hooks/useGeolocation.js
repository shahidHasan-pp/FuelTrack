import { useCallback, useEffect, useRef, useState } from 'react'
import { useLocationStore } from '../store/locationStore'

export const useGeolocation = () => {
  const { lat, lng, setLocation } = useLocationStore()
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)
  const [permission, setPermission] = useState('idle')
  const watchIdRef = useRef(null)

  const startWatching = useCallback(() => {
    if (!navigator.geolocation || watchIdRef.current !== null) return
    watchIdRef.current = navigator.geolocation.watchPosition(
      (pos) => {
        setLocation({ lat: pos.coords.latitude, lng: pos.coords.longitude })
        setLoading(false)
        setPermission('granted')
      },
      (geoError) => {
        setLoading(false)
        if (geoError.code === 1) {
          setPermission('denied')
          setError('Location permission denied. Please enable it from browser settings.')
          return
        }
        setError('Unable to fetch your location')
      },
      { enableHighAccuracy: true, maximumAge: 5000, timeout: 15000 }
    )
  }, [setLocation])

  const requestLocation = useCallback(() => {
    if (!navigator.geolocation) {
      setPermission('unsupported')
      setError('Geolocation is not supported on this device/browser.')
      return
    }

    setLoading(true)
    setError(null)
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setLocation({ lat: pos.coords.latitude, lng: pos.coords.longitude })
        setPermission('granted')
        setLoading(false)
        startWatching()
      },
      (geoError) => {
        setLoading(false)
        if (geoError.code === 1) {
          setPermission('denied')
          setError('Location permission denied. Please enable it from browser settings.')
          return
        }
        setError('Unable to fetch your location')
      },
      { enableHighAccuracy: true, timeout: 15000, maximumAge: 0 }
    )
  }, [setLocation, startWatching])

  useEffect(() => {
    if (!navigator.geolocation) {
      setPermission('unsupported')
      setError('Geolocation is not supported on this device/browser.')
      return
    }

    if (navigator.permissions?.query) {
      navigator.permissions
        .query({ name: 'geolocation' })
        .then((result) => {
          setPermission(result.state)
          if (result.state === 'granted') {
            startWatching()
          }
          result.onchange = () => {
            setPermission(result.state)
            if (result.state === 'granted') {
              requestLocation()
            }
          }
        })
        .catch(() => {
          setPermission('idle')
        })
    }

    return () => {
      if (watchIdRef.current !== null) {
        navigator.geolocation.clearWatch(watchIdRef.current)
        watchIdRef.current = null
      }
    }
  }, [requestLocation, startWatching])

  return { lat, lng, loading, error, permission, requestLocation }
}
