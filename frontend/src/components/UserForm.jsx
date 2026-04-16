export function UserForm({ form, setForm, onSubmit, loading }) {
  const update = (key, value) => setForm((prev) => ({ ...prev, [key]: value }))

  return (
    <form onSubmit={onSubmit} className="rounded-3xl border border-slate-800 bg-slate-900/70 p-6 shadow-glow">
      <div className="grid gap-4 md:grid-cols-2">
        <label className="space-y-2">
          <span className="text-sm text-slate-300">City</span>
          <input
            className="w-full rounded-2xl border border-slate-700 bg-slate-950 px-4 py-3 outline-none focus:border-cyan-400"
            value={form.city}
            onChange={(e) => update('city', e.target.value)}
            placeholder="Chennai"
          />
        </label>

        <label className="space-y-2">
          <span className="text-sm text-slate-300">Pincode</span>
          <input
            className="w-full rounded-2xl border border-slate-700 bg-slate-950 px-4 py-3 outline-none focus:border-cyan-400"
            value={form.pincode}
            onChange={(e) => update('pincode', e.target.value)}
            placeholder="620001"
          />
        </label>

        <label className="space-y-2">
          <span className="text-sm text-slate-300">Age group</span>
          <select
            className="w-full rounded-2xl border border-slate-700 bg-slate-950 px-4 py-3 outline-none focus:border-cyan-400"
            value={form.age_group}
            onChange={(e) => update('age_group', e.target.value)}
          >
            <option value="child">Child</option>
            <option value="adult">Adult</option>
            <option value="elderly">Elderly</option>
          </select>
        </label>

        <label className="space-y-2">
          <span className="text-sm text-slate-300">Health condition</span>
          <select
            className="w-full rounded-2xl border border-slate-700 bg-slate-950 px-4 py-3 outline-none focus:border-cyan-400"
            value={form.health_condition}
            onChange={(e) => update('health_condition', e.target.value)}
          >
            <option value="none">None</option>
            <option value="asthma">Asthma</option>
            <option value="heart_disease">Heart disease</option>
          </select>
        </label>
      </div>

      <button
        disabled={loading}
        className="mt-5 inline-flex items-center rounded-2xl bg-cyan-400 px-5 py-3 font-semibold text-slate-950 transition hover:bg-cyan-300 disabled:opacity-50"
      >
        {loading ? 'Analyzing…' : 'Translate AQI risk'}
      </button>
    </form>
  )
}