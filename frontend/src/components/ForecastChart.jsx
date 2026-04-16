import { Line } from 'react-chartjs-2'
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend } from 'chart.js'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend)

export function ForecastChart({ forecast }) {
  if (!forecast) {
    return <div className="rounded-3xl border border-dashed border-slate-700 p-6 text-slate-400">Forecast will appear here.</div>
  }

  const data = {
    labels: forecast.points.map((p) =>
      new Date(p.timestamp).toLocaleTimeString([], { hour: 'numeric' })
    ),
    datasets: [
      {
        label: 'Predicted AQI',
        data: forecast.points.map((p) => p.predicted_aqi),
        borderColor: '#22d3ee',
        backgroundColor: 'rgba(34,211,238,0.2)',
        tension: 0.35,
        fill: true,
      },
    ],
  }

  const options = {
    responsive: true,
    plugins: {
      legend: {
        labels: { color: '#cbd5e1' }
      }
    },
    scales: {
      x: {
        ticks: { color: '#94a3b8' },
        grid: { color: 'rgba(148,163,184,0.1)' }
      },
      y: {
        ticks: { color: '#94a3b8' },
        grid: { color: 'rgba(148,163,184,0.1)' }
      },
    },
  }

  return (
    <div className="rounded-3xl border border-slate-800 bg-slate-900/70 p-6 shadow-glow">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h3 className="text-lg font-semibold text-white">24-hour AQI forecast</h3>
          <p className="text-sm text-slate-400">
            Best hour outside: {new Date(forecast.best_hour_to_go_outside).toLocaleString()}
          </p>
        </div>
        <p className="text-xs text-slate-500">
          Method: {forecast.method} · RMSE: {forecast.rmse_estimate}
        </p>
      </div>
      <Line data={data} options={options} />
    </div>
  )
}