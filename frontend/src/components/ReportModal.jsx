import { useMemo, useState } from 'react'
import { motion } from 'framer-motion'
import confetti from 'canvas-confetti'
import api, { queueOfflineReport } from '../services/api'

const statusOptions = [
  { key: 'available', label: 'Available', style: 'bg-green-600' },
  { key: 'limited', label: 'Limited', style: 'bg-amber-600' },
  { key: 'empty', label: 'Sold Out', style: 'bg-red-600' }
]

const fuelTypes = ['octane', 'diesel', 'cng']

export default function ReportModal({ open, onClose, pump, location }) {
  const [photo, setPhoto] = useState(null)
  const [status, setStatus] = useState('available')
  const [fuelType, setFuelType] = useState('octane')
  const [waitTime, setWaitTime] = useState(10)
  const [feedback, setFeedback] = useState(null)
  const [loading, setLoading] = useState(false)

  const preview = useMemo(() => (photo ? URL.createObjectURL(photo) : null), [photo])
  if (!open || !pump) return null

  const submit = async () => {
    if (!photo) {
      setFeedback({ type: 'error', text: 'Please capture a live photo first.' })
      return
    }

    const form = new FormData()
    form.append('photo', photo)
    form.append('place_id', pump.place_id)
    form.append('fuel_type', fuelType)
    form.append('status', status)
    form.append('browser_lat', location.lat || 0)
    form.append('browser_lng', location.lng || 0)
    form.append('wait_time_min', waitTime)

    try {
      setLoading(true)
      if (!navigator.onLine) {
        await queueOfflineReport({
          photo,
          fields: {
            place_id: pump.place_id,
            fuel_type: fuelType,
            status,
            browser_lat: location.lat || 0,
            browser_lng: location.lng || 0,
            wait_time_min: waitTime
          }
        })
        setFeedback({ type: 'success', text: 'Saved offline. It will sync when your connection returns.' })
        return
      }

      const res = await api.post('/reports/verify', form, { headers: { 'Content-Type': 'multipart/form-data' } })
      const data = res.data.data
      if (data.verified) {
        confetti({ particleCount: 70, spread: 60 })
        setFeedback({ type: 'success', text: `+${data.reward_points} FuelCoins earned` })
      } else {
        setFeedback({ type: 'error', text: data.rejection_reason || 'Verification rejected' })
      }
    } catch (e) {
      setFeedback({ type: 'error', text: e.response?.data?.detail || 'Upload failed' })
    } finally {
      setLoading(false)
    }
  }

  return (
    <motion.div initial={{ y: 300 }} animate={{ y: 0 }} className="fixed inset-0 z-[60] rounded-t-2xl bg-white p-4 dark:bg-slate-900">
      <h2 className="mb-2 text-lg font-bold">Report for {pump.name}</h2>

      <label className="mb-3 block rounded-xl border border-dashed p-3 text-sm">
        Camera photo
        <input type="file" accept="image/*" capture="environment" onChange={(e) => setPhoto(e.target.files?.[0] || null)} />
      </label>
      {preview && <img src={preview} alt="preview" className="mb-3 h-24 w-24 rounded-lg object-cover" />}

      <div className="mb-3 grid grid-cols-3 gap-2">
        {statusOptions.map((s) => (
          <button
            key={s.key}
            onClick={() => setStatus(s.key)}
            className={`rounded-lg p-2 text-xs text-white ${s.style} ${status === s.key ? 'ring-2 ring-offset-2' : ''}`}
          >
            {s.label}
          </button>
        ))}
      </div>

      <div className="mb-3 flex gap-2">
        {fuelTypes.map((t) => (
          <button
            key={t}
            onClick={() => setFuelType(t)}
            className={`rounded-lg px-3 py-2 text-sm ${fuelType === t ? 'bg-accent text-white' : 'bg-slate-200 dark:bg-slate-700'}`}
          >
            {t.toUpperCase()}
          </button>
        ))}
      </div>

      <label className="mb-3 block text-sm">
        Wait time: {waitTime} min
        <input
          type="range"
          min="0"
          max="120"
          value={waitTime}
          onChange={(e) => setWaitTime(Number(e.target.value))}
          className="w-full"
        />
      </label>

      {feedback && (
        <p className={`mb-2 text-sm ${feedback.type === 'error' ? 'text-red-600' : 'text-green-600'}`}>
          {feedback.text}
        </p>
      )}

      <div className="grid grid-cols-2 gap-2">
        <button onClick={submit} disabled={loading} className="rounded-lg bg-primary px-4 py-2 text-white">
          {loading ? 'Submitting...' : 'Submit'}
        </button>
        <button onClick={onClose} className="rounded-lg bg-slate-200 px-4 py-2 dark:bg-slate-700">
          Close
        </button>
      </div>
    </motion.div>
  )
}
