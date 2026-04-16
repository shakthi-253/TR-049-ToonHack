const colorMap = {
  Safe: 'from-emerald-500/20 to-emerald-400/5 border-emerald-400/30 text-emerald-300',
  Caution: 'from-amber-500/20 to-amber-400/5 border-amber-400/30 text-amber-300',
  Harmful: 'from-orange-500/20 to-orange-400/5 border-orange-400/30 text-orange-300',
  Hazardous: 'from-red-500/20 to-red-400/5 border-red-400/30 text-red-300',
}

export function AQICard({ advisory, loading }) {
  if (loading) {
    return <div className="animate-pulse rounded-3xl border border-slate-800 bg-slate-900/70 p-6 h-56" />
  }

  if (!advisory) {
    return <div className="rounded-3xl border border-dashed border-slate-700 p-6 text-slate-400">Search a location to view AQI.</div>
  }

  return (
    <div className={`rounded-3xl border bg-gradient-to-br ${colorMap[advisory.risk_level]} p-6 shadow-glow`}>
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-sm uppercase tracking-[0.2em] text-slate-400">Current AQI</p>
          <h2 className="mt-3 text-6xl font-black text-white">{advisory.aqi_score}</h2>
          <p className="mt-2 text-lg font-semibold text-white">{advisory.risk_level} · {advisory.category}</p>
        </div>
        <div className="rounded-2xl bg-slate-950/40 px-4 py-3 text-right">
          <p className="text-xs uppercase tracking-[0.2em] text-slate-400">Dominant</p>
          <p className="mt-2 text-xl font-bold text-white">{advisory.dominant_pollutant}</p>
        </div>
      </div>
      <p className="mt-5 max-w-2xl text-sm text-slate-200">{advisory.explanation}</p>
    </div>
  )
}