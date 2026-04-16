import { MapContainer, TileLayer, CircleMarker, Popup } from 'react-leaflet'
import 'leaflet/dist/leaflet.css'

const colorFor = (risk) =>
  ({
    Safe: '#22c55e',
    Caution: '#f59e0b',
    Harmful: '#f97316',
    Hazardous: '#ef4444',
  }[risk] || '#22d3ee')

export function HeatmapView({ advisory, points }) {
  if (!advisory) {
    return <div className="rounded-3xl border border-dashed border-slate-700 p-6 text-slate-400">Heatmap loads after a location search.</div>
  }

  return (
    <div className="rounded-3xl border border-slate-800 bg-slate-900/70 p-3 shadow-glow h-[420px]">
      <MapContainer
        center={[advisory.coordinates.latitude, advisory.coordinates.longitude]}
        zoom={11}
        scrollWheelZoom
        className="h-full w-full"
      >
        <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />

        {points.map((point) => (
          <CircleMarker
            key={`${point.latitude}-${point.longitude}`}
            center={[point.latitude, point.longitude]}
            radius={16}
            pathOptions={{
              color: colorFor(point.risk_level),
              fillColor: colorFor(point.risk_level),
              fillOpacity: 0.45,
            }}
          >
            <Popup>
              <div className="text-slate-900">
                <strong>{point.location_name}</strong>
                <br />
                PM2.5: {Math.round(point.pm25)}
                <br />
                {point.risk_level}
              </div>
            </Popup>
          </CircleMarker>
        ))}
      </MapContainer>
    </div>
  )
}