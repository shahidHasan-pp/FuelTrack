import { useState } from 'react'

export default function Profile() {
  const [carType, setCarType] = useState(localStorage.getItem('fueltrack_car_type') || '')

  const save = () => {
    localStorage.setItem('fueltrack_car_type', carType)
  }

  return (
    <div className="space-y-3 p-4 pb-24">
      <h1 className="text-lg font-bold">Profile</h1>
      <input
        value={carType}
        onChange={(e) => setCarType(e.target.value)}
        placeholder="e.g. 2004 Toyota Premio"
        className="w-full rounded-xl border p-3"
      />
      <button onClick={save} className="rounded-xl bg-primary px-4 py-2 text-white">Save</button>
    </div>
  )
}
