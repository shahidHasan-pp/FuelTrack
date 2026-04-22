import { NavLink } from 'react-router-dom'
import { MapPin, PlusCircle, Fuel, Wallet, UserCircle } from 'lucide-react'

const items = [
  { to: '/', label: 'Map', icon: MapPin },
  { to: '/report', label: 'Report', icon: PlusCircle, fab: true },
  { to: '/rationing', label: 'Stations', icon: Fuel },
  { to: '/wallet', label: 'Wallet', icon: Wallet },
  { to: '/profile', label: 'Profile', icon: UserCircle }
]

export default function BottomNav() {
  return (
    <nav className="fixed bottom-0 left-0 right-0 z-50 border-t border-slate-200 bg-white/95 pb-safe dark:border-slate-700 dark:bg-slate-900/95">
      <ul className="mx-auto flex max-w-lg items-center justify-around py-2">
        {items.map((item) => {
          const Icon = item.icon
          return (
            <li key={item.to}>
              <NavLink
                to={item.to}
                className={({ isActive }) =>
                  `flex flex-col items-center text-xs ${isActive ? 'text-primary' : 'text-slate-500'} ${item.fab ? 'relative -top-4 rounded-full bg-primary p-3 text-white shadow-md' : 'p-2'}`
                }
              >
                <Icon size={18} />
                {!item.fab && <span>{item.label}</span>}
              </NavLink>
            </li>
          )
        })}
      </ul>
    </nav>
  )
}
