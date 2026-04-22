import { useMemo, useState } from 'react'
import MapView from '../components/MapView'
import PumpCard from '../components/PumpCard'
import ReportModal from '../components/ReportModal'
import AdBanner from '../components/AdBanner'
import { useGeolocation } from '../hooks/useGeolocation'
import { usePumps } from '../hooks/usePumps'
import api from '../services/api'

export default function Home() {
  const { lat, lng, loading, error, permission, requestLocation } = useGeolocation()
  const { pumps } = usePumps(lat, lng)
  const [selectedPump, setSelectedPump] = useState(null)

  const center = useMemo(() => (lat && lng ? { lat, lng } : null), [lat, lng])

  const queueIn = async (pump) => {
    await api.post('/queue/log', { place_id: pump.place_id, event: 'enter' })
  }

  return (
    <div className="space-y-3 px-3 pb-24 pt-3">
      <MapView pumps={pumps} center={center} onMarkerClick={setSelectedPump} />
      {permission !== 'granted' && (
        <div className="rounded-xl border border-emerald-200 bg-emerald-50 p-3 dark:border-emerald-900 dark:bg-emerald-950/30">
          <p className="text-sm font-medium">Enable location to see nearby fuel stations.</p>
          <p className="mt-1 text-xs text-slate-600 dark:text-slate-300">
            {permission === 'denied'
              ? 'Location is currently blocked. Enable it from your browser/site settings, then tap the button below.'
              : 'FuelTrack needs your current location to show nearby pumps and queue estimates.'}
          </p>
          <button onClick={requestLocation} className="mt-2 rounded-lg bg-primary px-3 py-2 text-sm text-white">
            Enable Location
          </button>
        </div>
      )}
      {loading && <p className="text-sm">Locating you...</p>}
      {error && <p className="text-sm text-red-600">{error}</p>}
      {selectedPump && <AdBanner lat={lat} lng={lng} placeId={selectedPump.place_id} />}
      <div className="space-y-2">
        {pumps.map((pump) => (
          <PumpCard key={pump.place_id} pump={pump} onReport={setSelectedPump} onQueueIn={queueIn} />
        ))}
      </div>

      <ReportModal open={Boolean(selectedPump)} onClose={() => setSelectedPump(null)} pump={selectedPump} location={{ lat, lng }} />
    </div>
  )
}
