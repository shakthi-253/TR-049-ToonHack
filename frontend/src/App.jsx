import { useMemo, useState } from 'react'
import { Wind, AlertTriangle, Sparkles } from 'lucide-react'
import { AQICard } from './components/AQICard'
import { UserForm } from './components/UserForm'
import { PollutantPanel } from './components/PollutantPanel'
import { ForecastChart } from './components/ForecastChart'
import { HeatmapView } from './components/HeatmapView'
import { AdvisorChat } from './components/AdvisorChat'
import { askAdvisor, fetchCurrent, fetchForecast, fetchHeatmap } from './lib/api'

const samples = [
  'Is it safe to go outside?',
  'Can I exercise today?',
  'Does my elderly parent need a mask?',
]

export default function App() {
  const [form, setForm] = useState({
    city: 'Chennai',
    pincode: '',
    age_group: 'adult',
    health_condition: 'none',
  })

  const [advisory, setAdvisory] = useState(null)
  const [forecast, setForecast] = useState(null)
  const [heatmap, setHeatmap] = useState([])
  const [chat, setChat] = useState(null)
  const [loading, setLoading] = useState(false)
  const [chatLoading, setChatLoading] = useState(false)
  const [error, setError] = useState('')

  const payload = useMemo(
    () => ({
      location: {
        city: form.city || null,
        pincode: form.pincode || null,
        country_code: 'IN',
      },
      profile: {
        age_group: form.age_group,
        health_condition: form.health_condition,
      },
    }),
    [form]
  )

  const runLookup = async (e) => {
    e?.preventDefault()
    setLoading(true)
    setError('')

    try {
      const [a, f, h] = await Promise.all([
        fetchCurrent(payload),
        fetchForecast(payload),
        fetchHeatmap(payload),
      ])
      setAdvisory(a.data)
      setForecast(f.data)
      setHeatmap(h.data)
    } catch (err) {
      setError(err?.response?.data?.detail || 'Unable to fetch AQI data right now.')
    } finally {
      setLoading(false)
    }
  }

  const handleAsk = async (query) => {
    setChatLoading(true)
    try {
      const res = await askAdvisor({ ...payload, query })
      setChat(res.data)
      setAdvisory(res.data.advisory)
    } catch (err) {
      setError(err?.response?.data?.detail || 'Advisor is unavailable right now.')
    } finally {
      setChatLoading(false)
    }
  }

  return (
    <div className="min-h-screen px-4 py-8 md:px-8">
      <div className="mx-auto max-w-7xl space-y-6">
        <header className="rounded-[2rem] border border-slate-800 bg-slate-900/70 p-6 shadow-glow">
          <div className="flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
            <div>
              <div className="inline-flex items-center gap-2 rounded-full border border-cyan-400/20 bg-cyan-400/10 px-3 py-1 text-xs uppercase tracking-[0.24em] text-cyan-300">
                <Wind size={14} /> Hyperlocal AQI Health Translator
              </div>
              <h1 className="mt-4 text-4xl font-black tracking-tight text-white md:text-5xl">
                Turn pollutant data into personal health guidance.
              </h1>
              <p className="mt-3 max-w-3xl text-slate-400">
                Real-time AQI, a rule-based AI advisor, voice support, forecast scoring, and a local heatmap in one hackathon-ready dashboard.
              </p>
            </div>

            <div className="flex flex-wrap gap-2">
              {samples.map((s) => (
                <span key={s} className="rounded-full border border-slate-700 px-3 py-1 text-xs text-slate-300">
                  {s}
                </span>
              ))}
            </div>
          </div>
        </header>

        {error ? (
          <div className="rounded-2xl border border-red-400/30 bg-red-500/10 p-4 text-red-200">
            <AlertTriangle className="mb-2" size={18} />
            {error}
          </div>
        ) : null}

        <div className="grid gap-6 xl:grid-cols-[1.2fr_0.8fr]">
          <div className="space-y-6">
            <AQICard advisory={advisory} loading={loading} />
            <UserForm form={form} setForm={setForm} onSubmit={runLookup} loading={loading} />
            <PollutantPanel advisory={advisory} />

            {advisory?.recommendations ? (
              <div className="rounded-3xl border border-slate-800 bg-slate-900/70 p-6 shadow-glow">
                <div className="mb-4 flex items-center gap-2 text-cyan-300">
                  <Sparkles size={18} /> Personalized recommendations
                </div>

                <div className="grid gap-3 md:grid-cols-2">
                  {advisory.recommendations.map((item) => (
                    <div key={item} className="rounded-2xl border border-slate-800 bg-slate-950/60 p-4 text-sm text-slate-200">
                      {item}
                    </div>
                  ))}
                </div>

                {advisory.alerts?.length ? (
                  <div className="mt-4 rounded-2xl border border-amber-400/20 bg-amber-400/10 p-4 text-sm text-amber-100">
                    {advisory.alerts.join(' ')}
                  </div>
                ) : null}
              </div>
            ) : null}
          </div>

          <AdvisorChat onAsk={handleAsk} response={chat} loading={chatLoading} />
        </div>

        <div className="grid gap-6 xl:grid-cols-[1fr_1fr]">
          <ForecastChart forecast={forecast} />
          <HeatmapView advisory={advisory} points={heatmap} />
        </div>

        <section className="rounded-3xl border border-slate-800 bg-slate-900/70 p-6 shadow-glow">
          <h2 className="text-xl font-bold text-white">Sample input and output</h2>
          <div className="mt-4 grid gap-4 md:grid-cols-3">
            <div className="rounded-2xl border border-slate-800 bg-slate-950/60 p-4 text-sm text-slate-300">
              Input: Chennai, elderly, heart disease. Query: “Can I exercise today?”
            </div>
            <div className="rounded-2xl border border-slate-800 bg-slate-950/60 p-4 text-sm text-slate-300">
              Output: Risk may be Harmful. Recommendation: avoid strenuous outdoor activity and monitor symptoms.
            </div>
            <div className="rounded-2xl border border-slate-800 bg-slate-950/60 p-4 text-sm text-slate-300">
              Fallback logic: intent detection uses rule-based matching if no LLM is wired in.
            </div>
          </div>
        </section>
      </div>
    </div>
  )
}