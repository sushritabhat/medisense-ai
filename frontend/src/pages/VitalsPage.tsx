import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Activity, CheckCircle, AlertTriangle, TrendingUp } from 'lucide-react'
import toast from 'react-hot-toast'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts'
import { vitalsService } from '../services'
import UrgencyBadge from '../components/UrgencyBadge'
import Spinner from '../components/Spinner'
import { formatDate } from '../utils/helpers'

interface VitalInput { temperature: string; heart_rate: string; systolic_bp: string; diastolic_bp: string; spo2: string; notes: string }

export default function VitalsPage() {
  const [form, setForm] = useState<VitalInput>({ temperature: '', heart_rate: '', systolic_bp: '', diastolic_bp: '', spo2: '', notes: '' })
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<any>(null)
  const [history, setHistory] = useState<any[]>([])
  const [histLoading, setHistLoading] = useState(true)

  useEffect(() => {
    vitalsService.history(15).then(r => setHistory(r.data.vitals ?? [])).finally(() => setHistLoading(false))
  }, [result])

  const setField = (k: keyof VitalInput) => (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) =>
    setForm(f => ({ ...f, [k]: e.target.value }))

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    const payload: any = {}
    if (form.temperature) payload.temperature = parseFloat(form.temperature)
    if (form.heart_rate) payload.heart_rate = parseInt(form.heart_rate)
    if (form.systolic_bp) payload.systolic_bp = parseInt(form.systolic_bp)
    if (form.diastolic_bp) payload.diastolic_bp = parseInt(form.diastolic_bp)
    if (form.spo2) payload.spo2 = parseFloat(form.spo2)
    if (form.notes) payload.notes = form.notes
    if (!Object.keys(payload).filter(k => k !== 'notes').length) { toast.error('Please enter at least one vital sign.'); return }
    setLoading(true); setResult(null)
    try {
      const res = await vitalsService.record(payload)
      setResult(res.data)
      setForm({ temperature: '', heart_rate: '', systolic_bp: '', diastolic_bp: '', spo2: '', notes: '' })
      toast.success('Vital signs recorded!')
    } catch (err: any) { toast.error(err?.response?.data?.detail ?? 'Failed to record vitals.') }
    finally { setLoading(false) }
  }

  const chartData = [...history].reverse().map(v => ({
    date: new Date(v.recorded_at).toLocaleDateString('en-IN', { day: '2-digit', month: 'short' }),
    Temperature: v.temperature, 'Heart Rate': v.heart_rate, SpO2: v.spo2,
    Systolic: v.systolic_bp, Diastolic: v.diastolic_bp,
  }))

  const fields = [
    { key: 'temperature', label: 'Body Temperature', unit: '°C', min: 34, max: 42, step: 0.1, placeholder: '37.0' },
    { key: 'heart_rate', label: 'Heart Rate', unit: 'bpm', min: 20, max: 300, step: 1, placeholder: '72' },
    { key: 'systolic_bp', label: 'Systolic BP', unit: 'mmHg', min: 50, max: 300, step: 1, placeholder: '120' },
    { key: 'diastolic_bp', label: 'Diastolic BP', unit: 'mmHg', min: 20, max: 200, step: 1, placeholder: '80' },
    { key: 'spo2', label: 'SpO2', unit: '%', min: 50, max: 100, step: 0.5, placeholder: '98' },
  ]

  const statusColor: Record<string, string> = {
    normal: 'bg-green-50 border-green-200 text-green-700',
    borderline: 'bg-amber-50 border-amber-200 text-amber-700',
    abnormal: 'bg-orange-50 border-orange-200 text-orange-700',
    critical: 'bg-red-50 border-red-200 text-red-700',
  }

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div>
        <h1 className="section-heading flex items-center gap-2"><Activity className="w-6 h-6 text-emerald-600" /> Vital Signs Monitor</h1>
        <p className="section-subheading">Record and track your vital signs for health monitoring.</p>
      </div>

      <form onSubmit={handleSubmit} className="card space-y-4">
        <div className="grid sm:grid-cols-2 gap-4">
          {fields.map(({ key, label, unit, min, max, step, placeholder }) => (
            <div key={key}>
              <label className="label">{label} <span className="text-gray-400 text-xs font-normal">({unit})</span></label>
              <input type="number" min={min} max={max} step={step} placeholder={placeholder}
                value={form[key as keyof VitalInput]}
                onChange={setField(key as keyof VitalInput)}
                className="input-field" />
            </div>
          ))}
        </div>
        <div>
          <label className="label">Notes <span className="text-gray-400 font-normal">(optional)</span></label>
          <textarea value={form.notes} onChange={setField('notes')} rows={2} placeholder="e.g. measured after rest, took medication…" className="input-field resize-none" />
        </div>
        <button type="submit" disabled={loading} className="btn-primary w-full flex items-center justify-center gap-2">
          {loading ? <Spinner size="sm" /> : <Activity className="w-4 h-4" />}
          {loading ? 'Recording…' : 'Record Vital Signs'}
        </button>
      </form>

      <AnimatePresence>
        {result && (
          <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} className="space-y-4">
            <div className="card">
              <div className="flex items-center gap-3 mb-4">
                <UrgencyBadge urgency={result.urgency} size="lg" />
                <span className="font-bold text-gray-900">Vital Sign Interpretation</span>
              </div>
              {result.abnormal_flags?.length > 0 && (
                <div className="mb-4 space-y-1.5">
                  {result.abnormal_flags.map((f: string, i: number) => (
                    <div key={i} className="flex items-start gap-2 bg-amber-50 border border-amber-200 rounded-xl p-2.5">
                      <AlertTriangle className="w-4 h-4 text-amber-500 mt-0.5 flex-shrink-0" />
                      <span className="text-sm text-amber-700">{f}</span>
                    </div>
                  ))}
                </div>
              )}
              <div className="grid sm:grid-cols-2 gap-3">
                {Object.entries(result.interpretation ?? {}).map(([key, val]: [string, any]) => (
                  <div key={key} className={`p-3 rounded-xl border ${statusColor[val.status] ?? 'bg-gray-50 border-gray-200'}`}>
                    <p className="text-xs font-semibold uppercase tracking-wide mb-0.5 opacity-70">{key.replace('_', ' ')}</p>
                    <p className="font-bold text-lg">{val.value} <span className="text-sm font-normal">{val.unit}</span></p>
                    <p className="text-xs mt-0.5">{val.message}</p>
                  </div>
                ))}
              </div>
              <div className="mt-4">
                <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">Recommendations</p>
                <ul className="space-y-1.5">
                  {result.recommendations?.slice(0, 4).map((r: string, i: number) => (
                    <li key={i} className="flex items-start gap-2 text-sm text-gray-700">
                      <CheckCircle className="w-4 h-4 text-teal-500 mt-0.5 flex-shrink-0" />{r}
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* History Chart */}
      {chartData.length > 1 && (
        <div className="card">
          <h2 className="font-bold text-gray-900 mb-4 flex items-center gap-2"><TrendingUp className="w-4 h-4 text-teal-600" /> Vital Signs History</h2>
          <ResponsiveContainer width="100%" height={220}>
            <LineChart data={chartData} margin={{ left: -20, right: 10 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
              <XAxis dataKey="date" tick={{ fontSize: 10 }} />
              <YAxis tick={{ fontSize: 10 }} />
              <Tooltip />
              <Legend iconType="circle" iconSize={8} wrapperStyle={{ fontSize: 11 }} />
              <Line type="monotone" dataKey="Temperature" stroke="#0d9488" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="Heart Rate" stroke="#3b82f6" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="SpO2" stroke="#10b981" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* History table */}
      {history.length > 0 && (
        <div className="card">
          <h2 className="font-bold text-gray-900 mb-3">Recent Records</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead><tr className="text-left text-xs text-gray-500 border-b border-gray-100">
                <th className="pb-2 pr-3">Date</th><th className="pb-2 pr-3">Temp</th><th className="pb-2 pr-3">HR</th>
                <th className="pb-2 pr-3">BP</th><th className="pb-2 pr-3">SpO2</th><th className="pb-2">Urgency</th>
              </tr></thead>
              <tbody className="divide-y divide-gray-50">
                {history.map((v: any) => (
                  <tr key={v.id} className="text-gray-700">
                    <td className="py-2 pr-3 text-xs text-gray-500 whitespace-nowrap">{formatDate(v.recorded_at)}</td>
                    <td className="py-2 pr-3">{v.temperature ? `${v.temperature}°C` : '—'}</td>
                    <td className="py-2 pr-3">{v.heart_rate ? `${v.heart_rate}` : '—'}</td>
                    <td className="py-2 pr-3">{v.systolic_bp ? `${v.systolic_bp}/${v.diastolic_bp}` : '—'}</td>
                    <td className="py-2 pr-3">{v.spo2 ? `${v.spo2}%` : '—'}</td>
                    <td className="py-2"><UrgencyBadge urgency={v.urgency} size="sm" /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}
