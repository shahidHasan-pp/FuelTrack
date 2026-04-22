import { useEffect, useState } from 'react'
import api from '../services/api'

export default function AdBanner({ lat, lng, placeId }) {
  const [ad, setAd] = useState(null)

  useEffect(() => {
    if (!lat || !lng) return
    api
      .get('/ads/contextual', { params: { lat, lng, place_id: placeId } })
      .then((res) => setAd(res.data.data))
      .catch(() => setAd(null))
  }, [lat, lng, placeId])

  if (!ad) return null
  return (
    <a href={ad.click_url} target="_blank" rel="noreferrer" className="block rounded-xl border bg-white p-3 shadow-md dark:bg-slate-800">
      <p className="text-xs text-slate-500">Powered by FuelTrack Ads</p>
      <h4 className="font-semibold">{ad.title}</h4>
      <img src={ad.creative_url} alt={ad.title} className="mt-2 h-24 w-full rounded-lg object-cover" />
    </a>
  )
}
