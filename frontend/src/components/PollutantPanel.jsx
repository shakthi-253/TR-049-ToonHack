export function PollutantPanel({ advisory }) {
  if (!advisory) return null

  return (
    <div className="grid gap-4 md:grid-cols-3">
      {advisory.pollutants.map((item) => (
        <div key={item.name} className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
          <p className="text-sm text-slate-400">{item.name}</p>
          <p className="mt-2 text-3xl font-bold text-white">{Math.round(item.value)}</p>
          <p className="text-sm text-slate-500">{item.unit}</p>
        </div>
      ))}
    </div>
  )
}