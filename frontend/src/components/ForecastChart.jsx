import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ResponsiveContainer,
  ReferenceLine,
} from 'recharts'

export function ForecastChart({ forecast }) {
  const hours = Array.isArray(forecast?.hours) ? forecast.hours : []
  const values = Array.isArray(forecast?.aqi_values) ? forecast.aqi_values : []

  const data = hours.map((hour, index) => ({
    hour,
    aqi: values[index] ?? null,
  }))

  return (
    <section className="rounded-3xl border border-slate-800 bg-slate-900/70 p-6 shadow-glow">
      <div className="mb-4">
        <h2 className="text-xl font-bold text-white">24-hour AQI trend</h2>
        <p className="text-sm text-slate-400">
          Forecasted AQI trend with best suggested outdoor window.
        </p>
      </div>

      {!data.length ? (
        <div className="rounded-2xl border border-dashed border-slate-700 bg-slate-950/40 p-5 text-sm text-slate-400">
          No forecast data yet. Fetch AQI data to view the 24-hour trend.
        </div>
      ) : (
        <>
          <div className="h-80 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="hour" stroke="#94a3b8" tick={{ fontSize: 12 }} />
                <YAxis stroke="#94a3b8" tick={{ fontSize: 12 }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#020617',
                    border: '1px solid #1e293b',
                    borderRadius: '16px',
                    color: '#fff',
                  }}
                />
                <ReferenceLine y={50} stroke="#22c55e" strokeDasharray="4 4" />
                <ReferenceLine y={100} stroke="#facc15" strokeDasharray="4 4" />
                <ReferenceLine y={200} stroke="#f97316" strokeDasharray="4 4" />
                <Line
                  type="monotone"
                  dataKey="aqi"
                  stroke="#22d3ee"
                  strokeWidth={3}
                  dot={{ r: 3 }}
                  activeDot={{ r: 5 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>

          <div className="mt-4 grid gap-3 md:grid-cols-2">
            <div className="rounded-2xl border border-slate-800 bg-slate-950/60 p-4 text-sm text-slate-300">
              <span className="block text-xs uppercase tracking-[0.2em] text-slate-500">
                Best time to go outside
              </span>
              <span className="mt-2 block text-lg font-semibold text-white">
                {forecast?.best_time || '--'}
              </span>
            </div>

            <div className="rounded-2xl border border-slate-800 bg-slate-950/60 p-4 text-sm text-slate-300">
              <span className="block text-xs uppercase tracking-[0.2em] text-slate-500">
                Forecast method
              </span>
              <span className="mt-2 block text-white">
                {forecast?.method || 'Simple baseline'}
              </span>
            </div>
          </div>

          {forecast?.rmse_note ? (
            <div className="mt-3 rounded-2xl border border-slate-800 bg-slate-950/60 p-4 text-sm text-slate-400">
              {forecast.rmse_note}
            </div>
          ) : null}
        </>
      )}
    </section>
  )
}