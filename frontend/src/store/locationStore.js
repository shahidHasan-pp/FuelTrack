import { create } from 'zustand'

export const useLocationStore = create((set) => ({
  lat: null,
  lng: null,
  setLocation: ({ lat, lng }) => set({ lat, lng })
}))
