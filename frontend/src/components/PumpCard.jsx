import { motion } from 'framer-motion'
import QueueBadge from './QueueBadge'

export default function PumpCard({ pump, onReport, onQueueIn }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      className="rounded-xl bg-white p-4 shadow-md dark:bg-slate-800"
    >
      <div className="mb-2 flex items-start justify-between">
        <div>
          <h3 className="font-semibold">{pump.name}</h3>
          <p className="text-sm text-slate-500">{pump.distance_km} km away</p>
        </div>
        <span className="rounded-full bg-slate-100 px-3 py-1 text-xs capitalize dark:bg-slate-700">
          {pump.current_status}
        </span>
      </div>
      <QueueBadge level={pump.queue_level} />
      <p className="mt-2 text-xs text-slate-500">Last verified: {pump.last_verified_at || 'N/A'}</p>
      <div className="mt-3 flex gap-2">
        <button onClick={() => onReport(pump)} className="flex-1 rounded-lg bg-primary px-3 py-2 text-sm text-white">
          Report Status
        </button>
        <button onClick={() => onQueueIn(pump)} className="flex-1 rounded-lg bg-amber-600 px-3 py-2 text-sm text-white">
          Queue In
        </button>
      </div>
    </motion.div>
  )
}
