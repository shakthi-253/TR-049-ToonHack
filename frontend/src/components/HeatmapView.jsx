import { MapContainer, TileLayer, CircleMarker, Popup } from 'react-leaflet'
import 'leaflet/dist/leaflet.css'

const riskColors = {
  Safe: '#22c55e',
  Caution: '#eab308',
  Harmful: '#f97316',
  Hazardous: '#ef4444',
}

export function HeatmapView({ advisory, points }) {
  const safePoints = Array.isArray(points) ? points : []

  const center =
    advisory?.coordinates && Array.isArray(advisory.coordinates)
      ? advisory.coordinates
      : safePoints.length
      ? [safePoints[0].lat, safePoints[0].lng]
      : [13.0827, 80.2707]

  return (
    <section className="rounded-3xl border border-slate-800 bg-slate-900/70 p-6 shadow-glow">
      <div className="mb-4">
        <h2 className="text-xl font-bold text-white">AQI heatmap</h2>
        <p className="text-sm text-slate-400">
          Nearby locations color-coded by air quality risk.
        </p>
      </div>

      <div className="overflow-hidden rounded-2xl border border-slate-800">
        <div className="h-80 w-full">
          <MapContainer center={center} zoom={12} scrollWheelZoom className="h-full w-full z-0">
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />

            {safePoints.map((point, index) => (
              <CircleMarker
                key={`${point.name || 'point'}-${index}`}
                center={[point.lat, point.lng]}
                radius={16}
                pathOptions={{
                  color: riskColors[point.risk_level] || '#38bdf8',
                  fillColor: riskColors[point.risk_level] || '#38bdf8',
                  fillOpacity: 0.45,
                }}
              >
                <Popup>
                  <div className="text-sm">
                    <div className="font-semibold">{point.name || 'AQI Point'}</div>
                    <div>AQI: {point.aqi ?? '--'}</div>
                    <div>Risk: {point.risk_level || 'Unknown'}</div>
                  </div>
                </Popup>
              </CircleMarker>
            ))}
          </MapContainer>
        </div>
      </div>

      {!safePoints.length ? (
        <div className="mt-4 rounded-2xl border border-dashed border-slate-700 bg-slate-950/40 p-5 text-sm text-slate-400">
          No nearby map points yet. Fetch AQI data to render nearby pollution points.
        </div>
      ) : null}
    </section>
  )
}