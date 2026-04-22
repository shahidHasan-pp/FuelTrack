import { useEffect, useState } from 'react'
import FuelCoinsBadge from '../components/FuelCoinsBadge'
import api from '../services/api'

export default function Wallet() {
  const [coins, setCoins] = useState(0)

  useEffect(() => {
    api.get('/rationing/my-log').then((res) => setCoins((res.data.data?.length || 0) * 3)).catch(() => setCoins(0))
  }, [])

  return (
    <div className="space-y-3 p-4 pb-24">
      <FuelCoinsBadge coins={coins} />
      <button className="rounded-xl bg-primary px-4 py-2 text-white">Redeem at Partner</button>
    </div>
  )
}
