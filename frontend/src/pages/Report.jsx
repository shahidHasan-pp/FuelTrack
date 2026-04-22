import { useState } from 'react'
import ReportModal from '../components/ReportModal'
import { useGeolocation } from '../hooks/useGeolocation'

export default function Report() {
  const { lat, lng } = useGeolocation()
  const [pump] = useState({ place_id: 'manual', name: 'Manual Pump Report' })
  const [open, setOpen] = useState(true)

  return <ReportModal open={open} onClose={() => setOpen(false)} pump={pump} location={{ lat, lng }} />
}
