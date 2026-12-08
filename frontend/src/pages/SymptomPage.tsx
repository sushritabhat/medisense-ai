import React, { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Stethoscope, AlertCircle, CheckCircle, ShieldCheck, Heart } from 'lucide-react'
import toast from 'react-hot-toast'
import { assessmentService } from '../services'
import UrgencyBadge from '../components/UrgencyBadge'
import FeatureImportanceChart from '../components/FeatureImportanceChart'
import Spinner from '../components/Spinner'
import { getUrgencyBgColor } from '../utils/helpers'

const DURATIONS = ['Less than 1 day', '1–3 days', '3–7 days', '1–2 weeks', 'More than 2 weeks']

export default function SymptomPage() {
  const [symptoms, setSymptoms] = useState('')
  const [duration, setDuration] = useState('')
  const [age, setAge] = useState('')
  const [context, setContext] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<any>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (symptoms.trim().length < 10) { toast.error('Please describe your symptoms in more detail (at least 10 characters).'); return }
    setLoading(true); setResult(null)
    try {
      const res = await assessmentService.analyseSymptoms({
        symptoms,
        duration: duration || undefined,
        age: age ? parseInt(age) : undefined,
        additional_context: context || undefined,
      })
      setResult(res.data)
    } catch (err: any) {
      toast.error(err?.response?.data?.detail ?? 'Analysis failed. Please check your connection and try again.')
    } finally { setLoading(false) }
  }

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div>
        <h1 className="section-heading flex items-center gap-2"><Stethoscope className="w-6 h-6 text-teal-600" /> AI Symptom Checker</h1>
        <p className="section-subheading">Describe your symptoms in detail for AI-assisted preliminary analysis.</p>
      </div>

      <form onSubmit={handleSubmit} className="card space-y-5">
        {/* Symptom description */}
        <div>
          <label className="label">Describe your symptoms *</label>
          <textarea
            value={symptoms}
            onChange={e => setSymptoms(e.target.value)}
            rows={5}
            placeholder="e.g. I have had a persistent headache for 2 days along with mild fever and fatigue. The headache is mostly on one side and gets worse in bright light…"
            className="input-field resize-none"
          />
          <p className="text-xs text-gray-400 mt-1">{symptoms.length}/2000 — be as specific as possible for better results</p>
        </div>

        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="label">Duration of symptoms</label>
            <select value={duration} onChange={e => setDuration(e.target.value)} className="input-field">
              <option value="">Select duration…</option>
              {DURATIONS.map(d => <option key={d} value={d}>{d}</option>)}
            </select>
          </div>
          <div>
            <label className="label">Age <span className="text-gray-400 font-normal">(optional)</span></label>
            <input
              type="number" min={1} max={120} value={age}
              onChange={e => setAge(e.target.value)}
              placeholder="e.g. 28" className="input-field"
            />
          </div>
        </div>

        <div>
          <label className="label">Additional context <span className="text-gray-400 font-normal">(optional)</span></label>
          <textarea
            value={context} onChange={e => setContext(e.target.value)} rows={2}
            placeholder="e.g. pre-existing conditions, recent travel, known allergies, current medications…"
            className="input-field resize-none"
          />
        </div>

        {/* Auto-severity notice */}
        <div className="flex items-start gap-2 p-3 bg-blue-50 rounded-xl border border-blue-100">
          <ShieldCheck className="w-4 h-4 text-blue-600 mt-0.5 flex-shrink-0" />
          <p className="text-xs text-blue-700">
            <strong>Auto-Severity Detection:</strong> MediSense-AI automatically calculates symptom severity from your description using natural language analysis — no manual rating needed.
          </p>
        </div>

        <button type="submit" disabled={loading} className="btn-primary w-full flex items-center justify-center gap-2">
          {loading ? <Spinner size="sm" /> : <Stethoscope className="w-4 h-4" />}
          {loading ? 'Analysing your symptoms…' : 'Analyse Symptoms'}
        </button>
      </form>

      <AnimatePresence>
        {result && (
          <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} className="space-y-4">

            {/* Urgency + Severity Card */}
            <div className={`card border-2 ${getUrgencyBgColor(result.urgency)}`}>
              <div className="flex items-center gap-3 mb-3 flex-wrap">
                <UrgencyBadge urgency={result.urgency} size="lg" />
                {result.auto_severity && (
                  <span className="text-sm font-semibold text-gray-600 bg-white/70 px-3 py-1 rounded-full border">
                    Detected Severity: {result.auto_severity}/10
                  </span>
                )}
              </div>

              {result.urgency === 'HIGH' && (
                <div className="flex items-start gap-2 bg-red-100 rounded-xl p-3 mb-3">
                  <AlertCircle className="w-4 h-4 text-red-600 mt-0.5 flex-shrink-0" />
                  <p className="text-sm text-red-700 font-medium">⚠️ Potential emergency signs detected. Please seek immediate medical attention.</p>
                </div>
              )}

              {/* Possible Conditions */}
              <div className="mb-3">
                <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">Possible Conditions / Categories</p>
                <div className="flex flex-wrap gap-2">
                  {result.possible_conditions?.map((c: string) => (
                    <span key={c} className="bg-white border border-gray-200 text-gray-700 text-xs font-medium px-3 py-1 rounded-full">{c}</span>
                  ))}
                </div>
              </div>

              <p className="text-sm text-gray-700 leading-relaxed">{result.explanation}</p>
            </div>

            {/* Precautions (NEW — prominent section) */}
            {result.precautions?.length > 0 && (
              <div className="card border border-orange-100 bg-orange-50">
                <h3 className="font-bold text-gray-900 mb-3 flex items-center gap-2">
                  <ShieldCheck className="w-5 h-5 text-orange-600" />
                  ⚠️ Precaution Measures
                </h3>
                <ul className="space-y-2">
                  {result.precautions.map((p: string, i: number) => (
                    <li key={i} className="flex items-start gap-2 text-sm text-gray-800">
                      <span className="text-orange-500 mt-0.5 flex-shrink-0">•</span>
                      {p}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Recommendations */}
            <div className="card">
              <h3 className="font-bold text-gray-900 mb-3 flex items-center gap-2">
                <CheckCircle className="w-5 h-5 text-teal-600" />
                📋 Recommendations
              </h3>
              <ul className="space-y-2">
                {result.recommendations?.map((r: string, i: number) => (
                  <li key={i} className="flex items-start gap-2 text-sm text-gray-700">
                    <CheckCircle className="w-4 h-4 text-teal-500 mt-0.5 flex-shrink-0" />
                    {r}
                  </li>
                ))}
              </ul>
              <div className="mt-4 p-3 bg-blue-50 rounded-xl border border-blue-100">
                <p className="text-sm font-semibold text-blue-800">When to seek care:</p>
                <p className="text-sm text-blue-700 mt-1">{result.when_to_seek_care}</p>
              </div>
            </div>

            {/* Lifestyle Tips */}
            {result.lifestyle_tips?.length > 0 && (
              <div className="card border border-green-100 bg-green-50">
                <h3 className="font-bold text-gray-900 mb-3 flex items-center gap-2">
                  <Heart className="w-5 h-5 text-green-600" />
                  💚 Lifestyle Recommendations
                </h3>
                <ul className="space-y-2">
                  {result.lifestyle_tips.map((t: string, i: number) => (
                    <li key={i} className="flex items-start gap-2 text-sm text-gray-700">
                      <span className="text-green-600 mt-0.5 flex-shrink-0">✓</span>
                      {t}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Feature Importance */}
            {result.feature_importance && Object.keys(result.feature_importance).length > 0 && (
              <FeatureImportanceChart data={result.feature_importance} title="AI Explainability — Contributing Factors" />
            )}

            {/* Disclaimer */}
            <div className="text-xs text-gray-400 p-3 bg-gray-50 rounded-xl border border-gray-100 leading-relaxed">
              {result.disclaimer}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
