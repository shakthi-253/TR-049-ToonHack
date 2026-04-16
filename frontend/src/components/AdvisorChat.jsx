import { Mic, Volume2 } from 'lucide-react'
import { useState } from 'react'

export function AdvisorChat({ onAsk, response, loading }) {
  const [query, setQuery] = useState('Is it safe to go outside?')

  const speak = () => {
    if (!response?.answer || !window.speechSynthesis) return
    const utterance = new SpeechSynthesisUtterance(`${response.answer}. ${response.follow_up}`)
    window.speechSynthesis.speak(utterance)
  }

  const startListening = () => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    if (!SpeechRecognition) {
      return alert('Speech recognition is not supported in this browser.')
    }

    const recognition = new SpeechRecognition()
    recognition.lang = 'en-IN'
    recognition.onresult = (event) => {
      setQuery(event.results[0][0].transcript)
    }
    recognition.start()
  }

  return (
    <div className="rounded-3xl border border-slate-800 bg-slate-900/70 p-6 shadow-glow">
      <div className="flex items-center justify-between gap-3">
        <div>
          <h3 className="text-lg font-semibold text-white">AI Health Advisor</h3>
          <p className="text-sm text-slate-400">
            Ask in plain language. Voice input and speech output included.
          </p>
        </div>

        <div className="flex gap-2">
          <button
            onClick={startListening}
            className="rounded-2xl border border-slate-700 p-3 text-slate-200 hover:border-cyan-400"
            aria-label="Start voice input"
          >
            <Mic size={18} />
          </button>

          <button
            onClick={speak}
            className="rounded-2xl border border-slate-700 p-3 text-slate-200 hover:border-cyan-400"
            aria-label="Speak response"
          >
            <Volume2 size={18} />
          </button>
        </div>
      </div>

      <div className="mt-4 flex flex-col gap-3 md:flex-row">
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          className="flex-1 rounded-2xl border border-slate-700 bg-slate-950 px-4 py-3 outline-none focus:border-cyan-400"
          placeholder="Can I exercise today?"
        />
        <button
          disabled={loading}
          onClick={() => onAsk(query)}
          className="rounded-2xl bg-cyan-400 px-5 py-3 font-semibold text-slate-950 disabled:opacity-50"
        >
          {loading ? 'Thinking…' : 'Ask advisor'}
        </button>
      </div>

      <div className="mt-5 rounded-2xl border border-slate-800 bg-slate-950/70 p-4 min-h-[150px]">
        {response ? (
          <>
            <p className="text-xs uppercase tracking-[0.2em] text-cyan-300">
              Intent: {response.intent}
            </p>
            <p className="mt-3 text-base text-slate-100">{response.answer}</p>
            <p className="mt-3 text-sm text-slate-400">{response.follow_up}</p>
          </>
        ) : (
          <p className="text-sm text-slate-500">
            Try: “Can my child play outside?” or “Do I need a mask for my commute?”
          </p>
        )}
      </div>
    </div>
  )
}