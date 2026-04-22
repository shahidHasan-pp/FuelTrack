import { Navigate, Route, Routes, useLocation } from 'react-router-dom'
import { useEffect } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import BottomNav from './components/BottomNav'
import Home from './pages/Home'
import StationDetail from './pages/StationDetail'
import Report from './pages/Report'
import Rationing from './pages/Rationing'
import Wallet from './pages/Wallet'
import Profile from './pages/Profile'
import Auth from './pages/Auth'
import { useAuth } from './hooks/useAuth'
import { flushOfflineReports } from './services/api'

function ProtectedRoute({ children }) {
  const { isAuthenticated } = useAuth()
  return isAuthenticated ? children : <Navigate to="/auth" replace />
}

function AnimatedPage({ children }) {
  return (
    <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -8 }}>
      {children}
    </motion.div>
  )
}

export default function App() {
  const location = useLocation()
  const showNav = location.pathname !== '/auth'
  useEffect(() => {
    flushOfflineReports()
    const handler = () => flushOfflineReports()
    window.addEventListener('online', handler)
    return () => window.removeEventListener('online', handler)
  }, [])

  return (
    <div className="mx-auto min-h-screen max-w-lg bg-gradient-to-b from-emerald-50 to-white dark:from-slate-900 dark:to-slate-950">
      <AnimatePresence mode="wait">
        <Routes location={location} key={location.pathname}>
          <Route path="/auth" element={<AnimatedPage><Auth /></AnimatedPage>} />
          <Route path="/" element={<ProtectedRoute><AnimatedPage><Home /></AnimatedPage></ProtectedRoute>} />
          <Route path="/station/:id" element={<ProtectedRoute><AnimatedPage><StationDetail /></AnimatedPage></ProtectedRoute>} />
          <Route path="/report" element={<ProtectedRoute><AnimatedPage><Report /></AnimatedPage></ProtectedRoute>} />
          <Route path="/rationing" element={<ProtectedRoute><AnimatedPage><Rationing /></AnimatedPage></ProtectedRoute>} />
          <Route path="/wallet" element={<ProtectedRoute><AnimatedPage><Wallet /></AnimatedPage></ProtectedRoute>} />
          <Route path="/profile" element={<ProtectedRoute><AnimatedPage><Profile /></AnimatedPage></ProtectedRoute>} />
        </Routes>
      </AnimatePresence>
      {showNav && <BottomNav />}
    </div>
  )
}
