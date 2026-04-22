import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import api from '../services/api'

export default function StationDetail() {
  const { id } = useParams()
  const [data, setData] = useState(null)

  useEffect(() => {
    api.get(`/pumps/${id}`).then((res) => setData(res.data.data))
  }, [id])

  if (!data) return <div className="p-4">Loading station details...</div>
  return (
    <div className="p-4 pb-24">
      <h1 className="text-xl font-bold">{data.pump.name}</h1>
      <p className="text-sm text-slate-500">{data.pump.address}</p>
      <div className="mt-4 space-y-2">
        {data.latest_reports.map((r) => (
          <div key={r.report_id} className="rounded-xl bg-white p-3 shadow-md dark:bg-slate-800">
            <p className="capitalize">{r.status} ({r.fuel_type})</p>
            <p className="text-xs text-slate-500">Trust: {r.trust_score}</p>
          </div>
        ))}
      </div>
    </div>
  )
}
