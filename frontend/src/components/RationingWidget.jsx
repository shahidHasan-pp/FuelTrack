import { useMemo, useState } from 'react'
import api from '../services/api'

export default function RationingWidget() {
  const [result, setResult] = useState(null)
  const [file, setFile] = useState(null)
  const [fuelType, setFuelType] = useState('octane')
  const [placeId, setPlaceId] = useState('')

  const ratio = useMemo(() => {
    if (!result) return 0
    const used = result.daily_limit - result.remaining_balance
    return Math.min(100, Math.round((used / result.daily_limit) * 100))
  }, [result])

  const onUpload = async () => {
    if (!file || !placeId) return
    const form = new FormData()
    form.append('receipt_photo', file)
    form.append('place_id', placeId)
    form.append('fuel_type', fuelType)

    const res = await api.post('/rationing/upload-receipt', form, { headers: { 'Content-Type': 'multipart/form-data' } })
    setResult(res.data.data)
  }

  return (
    <div className="rounded-xl bg-white p-4 shadow-md dark:bg-slate-800">
      <h3 className="font-semibold">Daily Ration</h3>
      <div className="my-3 h-3 w-full overflow-hidden rounded-full bg-slate-200 dark:bg-slate-700">
        <div className="h-full bg-primary" style={{ width: `${ratio}%` }} />
      </div>
      <input value={placeId} onChange={(e) => setPlaceId(e.target.value)} placeholder="Pump place_id" className="mb-2 w-full rounded-lg border p-2" />
      <select value={fuelType} onChange={(e) => setFuelType(e.target.value)} className="mb-2 w-full rounded-lg border p-2">
        <option value="octane">Octane</option>
        <option value="diesel">Diesel</option>
        <option value="cng">CNG</option>
      </select>
      <input type="file" accept="image/*" onChange={(e) => setFile(e.target.files?.[0] || null)} className="mb-2 w-full" />
      <button onClick={onUpload} className="rounded-lg bg-primary px-4 py-2 text-white">Upload receipt</button>
      {result && <p className="mt-2 text-sm">OCR liters: {result.liters_filled}L, remaining: {result.remaining_balance}L</p>}
    </div>
  )
}
