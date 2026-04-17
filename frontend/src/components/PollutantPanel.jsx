import { Activity, Wind, CloudSun } from 'lucide-react'

const pollutantMeta = {
  pm25: {
    label: 'PM2.5',
    unit: 'µg/m³',
    icon: Activity,
    color: 'from-rose-500/20 to-red-500/5',
  },
  no2: {
    label: 'NO₂',
    unit: 'µg/m³',
    icon: Wind,
    color: 'from-amber-500/20 to-yellow-500/5',
  },
  o3: {
    label: 'O₃',
    unit: 'µg/m³',
    icon: CloudSun,
    color: 'from-cyan-500/20 to-blue-500/5',
  },
}

export function PollutantPanel({ advisory }) {
  const pollutantObject = advisory?.pollutants || {}

  const pollutantList = Object.entries(pollutantObject).map(([key, value]) => ({
    key,
    value,
    ...(pollutantMeta[key] || {
      label: key.toUpperCase(),
      unit: '',
      icon: Activity,
      color: 'from-slate-500/20 to-slate-500/5',
    }),
  }))

  return (
    <section className="rounded-3xl border border-slate-800 bg-slate-900/70 p-6 shadow-glow">
      <div className="mb-4 flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white">Pollutant breakdown</h2>
          <p className="text-sm text-slate-400">
            PM2.5, NO₂, and O₃ values powering the health advisory.
          </p>
        </div>
      </div>

      {!pollutantList.length ? (
        <div className="rounded-2xl border border-dashed border-slate-700 bg-slate-950/40 p-5 text-sm text-slate-400">
          No pollutant data yet. Fetch AQI data to see pollutant details.
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-3">
          {pollutantList.map((item) => {
            const Icon = item.icon
            return (
              <div
                key={item.key}
                className={`rounded-2xl border border-slate-800 bg-gradient-to-br ${item.color} p-5`}
              >
                <div className="mb-4 flex items-center justify-between">
                  <div className="rounded-xl bg-slate-950/60 p-3 text-white">
                    <Icon size={18} />
                  </div>
                  <span className="text-xs uppercase tracking-[0.2em] text-slate-400">
                    {item.label}
                  </span>
                </div>

                <div className="text-3xl font-black text-white">
                  {typeof item.value === 'number' ? item.value.toFixed(1) : item.value ?? '--'}
                </div>

                <p className="mt-2 text-sm text-slate-300">{item.unit}</p>
              </div>
            )
          })}
        </div>
      )}
    </section>
  )
}