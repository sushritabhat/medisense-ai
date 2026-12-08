import React, { useState, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Layers, ChevronRight, ChevronLeft, CheckCircle, AlertCircle, Upload, X, ShieldCheck } from 'lucide-react'
import toast from 'react-hot-toast'
import { assessmentService } from '../services'
import UrgencyBadge from '../components/UrgencyBadge'
import FeatureImportanceChart from '../components/FeatureImportanceChart'
import Spinner from '../components/Spinner'
import { getUrgencyBgColor } from '../utils/helpers'

const STEPS = ['Symptoms', 'Medical Image']

export default function MultimodalPage() {
  const [step, setStep] = useState(0)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<any>(null)

  // Step 1 — Symptoms
  const [symptoms, setSymptoms] = useState('')

  // Step 2 — Image
  const [imageType, setImageType] = useState('skin')
  const [file, setFile] = useState<File | null>(null)
  const [preview, setPreview] = useState<string | null>(null)
  const fileRef = useRef<HTMLInputElement>(null)

  const handleFile = (f: File) => {
    setFile(f)
    const reader = new FileReader()
    reader.onload = e => setPreview(e.target?.result as string)
    reader.readAsDataURL(f)
  }

  const handleSubmit = async () => {
    setLoading(true); setResult(null)
    try {
      const payload: any = {}
      if (symptoms.trim()) { payload.symptoms = symptoms }
      if (file) { payload.file = file; payload.image_type = imageType }
      const res = await assessmentService.multimodal(payload)
      setResult(res.data)
    } catch { toast.error('Assessment failed. Please try again.') }
    finally { setLoading(false) }
  }

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div>
        <h1 className="section-heading flex items-center gap-2"><Layers className="w-6 h-6 text-purple-600" /> Full Multimodal Assessment</h1>
        <p className="section-subheading">Combine symptoms and medical images for a comprehensive AI analysis.</p>
      </div>

      {/* Step indicator */}
      <div className="flex items-center gap-2">
        {STEPS.map((s, i) => (
          <React.Fragment key={s}>
            <div className={`flex items-center gap-2 px-3 py-1.5 rounded-full text-sm font-medium transition-all ${i === step ? 'bg-purple-600 text-white' : i < step ? 'bg-purple-100 text-purple-700' : 'bg-gray-100 text-gray-400'}`}>
              <span className="w-5 h-5 rounded-full flex items-center justify-center text-xs font-bold">
                {i < step ? '✓' : i + 1}
              </span>
              <span className="hidden sm:block">{s}</span>
            </div>
            {i < STEPS.length - 1 && <div className={`flex-1 h-0.5 ${i < step ? 'bg-purple-300' : 'bg-gray-200'}`} />}
          </React.Fragment>
        ))}
      </div>

      <AnimatePresence mode="wait">
        {!result ? (
          <motion.div key={step} initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -20 }} className="card space-y-5">
            {step === 0 && (
              <>
                <h2 className="font-bold text-gray-900">Step 1: Describe Symptoms <span className="text-gray-400 font-normal">(optional)</span></h2>
                <div className="flex items-start gap-2 p-3 bg-blue-50 rounded-xl border border-blue-100 text-xs text-blue-700">
                  🤖 <span><strong>Auto-Severity Detection:</strong> MediSense-AI automatically calculates severity from your symptoms — no manual input needed.</span>
                </div>
                <div>
                  <label className="label">Symptoms</label>
                  <textarea value={symptoms} onChange={e => setSymptoms(e.target.value)} rows={5}
                    placeholder="Describe your symptoms…" className="input-field resize-none" />
                </div>
              </>
            )}
            {step === 1 && (
              <>
                <h2 className="font-bold text-gray-900">Step 2: Medical Image <span className="text-gray-400 font-normal">(optional)</span></h2>
                <div>
                  <label className="label">Image Type</label>
                  <select value={imageType} onChange={e => setImageType(e.target.value)} className="input-field">
                    <option value="skin">Skin Image</option>
                    <option value="xray">X-Ray</option>
                    <option value="prescription">Prescription</option>
                  </select>
                </div>
                {!preview ? (
                  <div onClick={() => fileRef.current?.click()}
                    className="border-2 border-dashed border-gray-300 rounded-xl p-8 text-center hover:border-purple-400 cursor-pointer transition-colors">
                    <Upload className="w-8 h-8 text-gray-300 mx-auto mb-2" />
                    <p className="text-gray-500 text-sm">Click to upload image (optional)</p>
                  </div>
                ) : (
                  <div className="relative">
                    <img src={preview} className="w-full max-h-56 object-contain rounded-xl border border-gray-200 bg-gray-50" />
                    <button onClick={() => { setFile(null); setPreview(null) }} className="absolute top-2 right-2 w-7 h-7 bg-red-500 text-white rounded-full flex items-center justify-center">
                      <X className="w-3.5 h-3.5" />
                    </button>
                  </div>
                )}
                <input ref={fileRef} type="file" accept="image/*" className="hidden"
                  onChange={e => e.target.files?.[0] && handleFile(e.target.files[0])} />
              </>
            )}

            <div className="flex items-center gap-3 pt-2">
              {step > 0 && (
                <button onClick={() => setStep(s => s - 1)} className="btn-secondary flex items-center gap-1">
                  <ChevronLeft className="w-4 h-4" /> Back
                </button>
              )}
              {step < STEPS.length - 1 ? (
                <button onClick={() => setStep(s => s + 1)} className="btn-primary flex items-center gap-1 ml-auto">
                  Next <ChevronRight className="w-4 h-4" />
                </button>
              ) : (
                <button onClick={handleSubmit} disabled={loading} className="btn-primary flex items-center justify-center gap-2 ml-auto min-w-[160px]">
                  {loading ? <Spinner size="sm" /> : <Layers className="w-4 h-4" />}
                  {loading ? 'Analysing…' : 'Run Full Assessment'}
                </button>
              )}
            </div>
          </motion.div>
        ) : (
          <motion.div key="result" initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} className="space-y-4">
            <div className={`card border-2 ${getUrgencyBgColor(result.urgency)}`}>
              <div className="flex items-center gap-3 mb-3">
                <UrgencyBadge urgency={result.urgency} size="lg" />
                <span className="font-bold text-gray-900">Multimodal Assessment Complete</span>
              </div>
              {result.urgency === 'HIGH' && (
                <div className="flex items-start gap-2 bg-red-100 rounded-xl p-3 mb-3">
                  <AlertCircle className="w-4 h-4 text-red-600 mt-0.5 flex-shrink-0" />
                  <p className="text-sm text-red-700 font-medium">⚠️ Potential emergency signs detected. Seek immediate medical attention.</p>
                </div>
              )}
              <div className="mb-3">
                <span className="text-xs font-semibold text-gray-500 uppercase">Modalities analysed: </span>
                {result.modalities_used?.map((m: string) => (
                  <span key={m} className="inline-flex items-center gap-1 ml-2 px-2 py-0.5 bg-white/80 rounded-full text-xs font-medium text-gray-600 border border-gray-200">✓ {m}</span>
                ))}
              </div>
              <p className="text-gray-700 text-sm leading-relaxed mb-3">{result.findings}</p>
              <p className="text-gray-600 text-sm leading-relaxed">{result.explanation}</p>
            </div>

            <div className="card">
              <h3 className="font-bold text-gray-900 mb-3">📋 Recommendations</h3>
              <ul className="space-y-2">
                {result.recommendations?.map((r: string, i: number) => (
                  <li key={i} className="flex items-start gap-2 text-sm text-gray-700">
                    <CheckCircle className="w-4 h-4 text-teal-500 mt-0.5 flex-shrink-0" />{r}
                  </li>
                ))}
              </ul>
              <div className="mt-4 p-3 bg-blue-50 rounded-xl border border-blue-100">
                <p className="text-sm font-semibold text-blue-800">When to seek care:</p>
                <p className="text-sm text-blue-700 mt-1">{result.when_to_seek_care}</p>
              </div>
            </div>

            {result.feature_contributions && Object.keys(result.feature_contributions).length > 0 && (
              <FeatureImportanceChart data={result.feature_contributions} title="Multimodal Feature Contributions (Explainability)" />
            )}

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

            {result.lifestyle_tips?.length > 0 && (
              <div className="card border border-green-100 bg-green-50">
                <h3 className="font-bold text-gray-900 mb-3">💚 Lifestyle Tips</h3>
                <ul className="space-y-2">
                  {result.lifestyle_tips.map((tip: string, i: number) => (
                    <li key={i} className="flex items-start gap-2 text-sm text-gray-800">
                      <span className="text-green-500 mt-0.5 flex-shrink-0">•</span>
                      {tip}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            <button onClick={() => { setResult(null); setStep(0) }} className="btn-secondary w-full">Start New Assessment</button>
            <div className="text-xs text-gray-400 p-3 bg-gray-50 rounded-xl border border-gray-100 leading-relaxed">{result.disclaimer}</div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
