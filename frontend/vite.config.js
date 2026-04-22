import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { VitePWA } from 'vite-plugin-pwa'

export default defineConfig({
  plugins: [
    react(),
    VitePWA({
      registerType: 'autoUpdate',
      manifest: {
        name: 'FuelTrack BD',
        short_name: 'FuelTrack',
        description: 'Real-time fuel availability in Bangladesh',
        theme_color: '#16a34a',
        background_color: '#ffffff',
        display: 'standalone',
        start_url: '/',
        icons: [
          { src: '/icon-192.png', sizes: '192x192', type: 'image/png' },
          { src: '/icon-512.png', sizes: '512x512', type: 'image/png' }
        ]
      },
      workbox: {
        globPatterns: ['**/*.{js,css,html,ico,png,svg}'],
        runtimeCaching: [
          {
            urlPattern: /^https:\/\/api\.fueltrack\.com\.bd\/api\/v1\/pumps/,
            handler: 'StaleWhileRevalidate',
            options: {
              cacheName: 'pumps-cache',
              expiration: { maxAgeSeconds: 300 }
            }
          }
        ]
      }
    })
  ]
})
