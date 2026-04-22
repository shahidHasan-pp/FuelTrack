import { APIProvider, Map, Marker } from '@vis.gl/react-google-maps'

const statusColor = {
  available: 'green',
  limited: 'orange',
  empty: 'red',
  unknown: 'gray'
}

export default function MapView({ pumps, center, onMarkerClick }) {
  return (
    <APIProvider apiKey={import.meta.env.VITE_GOOGLE_MAPS_KEY || ''}>
      <Map
        defaultZoom={14}
        defaultCenter={center || { lat: 23.8103, lng: 90.4125 }}
        center={center || { lat: 23.8103, lng: 90.4125 }}
        style={{ width: '100%', height: '46vh', borderRadius: 16 }}
        gestureHandling="greedy"
      >
        {pumps.map((pump) => (
          <Marker
            key={pump.place_id}
            position={{ lat: pump.lat, lng: pump.lng }}
            title={`${pump.name} (${pump.current_status})`}
            icon={`http://maps.google.com/mapfiles/ms/icons/${statusColor[pump.current_status] || 'gray'}-dot.png`}
            onClick={() => onMarkerClick(pump)}
          />
        ))}
      </Map>
    </APIProvider>
  )
}
