import React, { useState, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { ImageIcon, Upload, Camera, X, AlertTriangle, CheckCircle, Info, ShieldCheck } from 'lucide-react'
import toast from 'react-hot-toast'
import { assessmentService } from '../services'
import UrgencyBadge from '../components/UrgencyBadge'
import Spinner from '../components/Spinner'

type ImageType = 'skin' | 'xray' | 'prescription'

const IMAGE_TYPES: { key: ImageType; label: string; desc: string; color: string }[] = [
  { key: 'skin', label: '🔬 Skin', desc: 'Rashes, moles, lesions, dermatological concerns', color: 'bg-rose-50 border-rose-300 text-rose-700' },
  { key: 'xray', label: '🩻 X-Ray', desc: 'Chest, bone, or other radiological images', color: 'bg-slate-50 border-slate-300 text-slate-700' },
  { key: 'prescription', label: '💊 Prescription', desc: 'Extract text from prescription documents', color: 'bg-blue-50 border-blue-300 text-blue-700' },
]

export default function ImageAnalysisPage() {
  const [imageType, setImageType] = useState<ImageType>('skin')
  const [file, setFile] = useState<File | null>(null)
  const [preview, setPreview] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<any>(null)
  const fileRef = useRef<HTMLInputElement>(null)
  const cameraRef = useRef<HTMLInputElement>(null)

  const handleFile = (f: File) => {
    if (f.size > 10 * 1024 * 1024) { toast.error('File too large. Max 10MB.'); return }
    setFile(f); setResult(null)
    const reader = new FileReader()
    reader.onload = e => setPreview(e.target?.result as string)
    reader.readAsDataURL(f)
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    const f = e.dataTransfer.files[0]
    if (f && f.type.startsWith('image/')) handleFile(f)
  }

  const handleAnalyse = async () => {
    if (!file) { toast.error('Please select an image first.'); return }
    setLoading(true); setResult(null)
    try {
      const res = await assessmentService.analyseImage(imageType, file)
      setResult(res.data)
    } catch {
      toast.error('Image analysis failed. Please try again.')
    } finally { setLoading(false) }
  }

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div>
        <h1 className="section-heading flex items-center gap-2"><ImageIcon className="w-6 h-6 text-blue-600" /> Medical Image Analysis</h1>
        <p className="section-subheading">Upload a medical image for AI-assisted preliminary analysis.</p>
      </div>

      {/* Image type selector */}
      <div className="card">
        <label className="label mb-3">Select Image Type</label>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          {IMAGE_TYPES.map(({ key, label, desc, color }) => (
            <button key={key} type="button" onClick={() => { setImageType(key); setResult(null) }}
              className={`p-3 rounded-xl border-2 text-left transition-all ${imageType === key ? color + ' shadow-sm' : 'border-gray-200 hover:border-gray-300'}`}>
              <div className="font-semibold text-sm mb-0.5">{label}</div>
              <div className="text-xs text-gray-500">{desc}</div>
            </button>
          ))}
        </div>
      </div>

      {/* Upload area */}
      <div className="card">
        <label className="label mb-3">Upload Image</label>
        {!preview ? (
          <div onDrop={handleDrop} onDragOver={e => e.preventDefault()}
            className="border-2 border-dashed border-gray-300 rounded-xl p-10 text-center hover:border-teal-400 transition-colors cursor-pointer"
            onClick={() => fileRef.current?.click()}>
            <Upload className="w-10 h-10 text-gray-300 mx-auto mb-3" />
            <p className="text-gray-500 font-medium mb-1">Click to upload or drag & drop</p>
            <p className="text-xs text-gray-400">JPG, PNG, WebP — max 10MB</p>
          </div>
        ) : (
          <div className="relative">
            <img src={preview} alt="Preview" className="w-full max-h-72 object-contain rounded-xl border border-gray-200 bg-gray-50" />
            <button onClick={() => { setFile(null); setPreview(null); setResult(null) }}
              className="absolute top-2 right-2 w-8 h-8 bg-red-500 text-white rounded-full flex items-center justify-center hover:bg-red-600">
              <X className="w-4 h-4" />
            </button>
          </div>
        )}
        <input ref={fileRef} type="file" accept="image/*" className="hidden"
          onChange={e => e.target.files?.[0] && handleFile(e.target.files[0])} />
        <div className="flex gap-3 mt-3">
          <button type="button" onClick={() => fileRef.current?.click()} className="btn-secondary flex-1 flex items-center justify-center gap-2">
            <Upload className="w-4 h-4" /> Gallery
          </button>
          <button type="button" onClick={() => cameraRef.current?.click()} className="btn-secondary flex-1 flex items-center justify-center gap-2">
            <Camera className="w-4 h-4" /> Camera
          </button>
        </div>
        <input ref={cameraRef} type="file" accept="image/*" capture="environment" className="hidden"
          onChange={e => e.target.files?.[0] && handleFile(e.target.files[0])} />
        <button onClick={handleAnalyse} disabled={!file || loading}
          className="btn-primary w-full mt-4 flex items-center justify-center gap-2">
          {loading ? <Spinner size="sm" /> : <ImageIcon className="w-4 h-4" />}
          {loading ? 'Analysing…' : 'Analyse Image'}
        </button>
      </div>

      {/* Demo mode notice */}
      <div className="flex items-start gap-2 p-3 bg-blue-50 rounded-xl border border-blue-100">
        <Info className="w-4 h-4 text-blue-500 mt-0.5 flex-shrink-0" />
        <p className="text-xs text-blue-700 leading-relaxed">
          Image analysis uses pretrained computer vision features for demonstration. Results are <strong>not clinically validated</strong> and must not be used as medical diagnoses. Always consult a qualified healthcare professional.
        </p>
      </div>

      <AnimatePresence>
        {result && (
          <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} className="space-y-4">
            {result.demo_mode && (
              <div className="flex items-center gap-2 bg-amber-50 border border-amber-200 rounded-xl p-3">
                <AlertTriangle className="w-4 h-4 text-amber-600" />
                <span className="text-sm font-semibold text-amber-700">DEMONSTRATION MODE — results are not clinically validated</span>
              </div>
            )}
            <div className="card border border-gray-200">
              <div className="flex items-center gap-3 mb-3">
                <UrgencyBadge urgency={result.urgency} size="lg" />
                <span className="font-bold text-gray-900">Analysis Result</span>
              </div>
              <p className="text-sm font-semibold text-gray-700 mb-1">Finding:</p>
              <p className="text-gray-800 mb-3">{result.findings}</p>
              {result.confidence && (
                <div className="flex items-center gap-2 mb-3">
                  <span className="text-xs text-gray-500">Model confidence:</span>
                  <div className="flex-1 bg-gray-200 rounded-full h-2">
                    <div className="bg-teal-500 h-2 rounded-full" style={{ width: `${(result.confidence * 100).toFixed(0)}%` }} />
                  </div>
                  <span className="text-xs font-semibold text-gray-700">{(result.confidence * 100).toFixed(0)}%</span>
                </div>
              )}
              {result.image_type === 'prescription' && result.extracted_text && (
                <div className="bg-gray-50 rounded-xl p-3 border border-gray-200 mt-2">
                  <p className="text-xs font-semibold text-gray-600 mb-1">Extracted Text:</p>
                  <p className="text-sm text-gray-700 font-mono whitespace-pre-wrap">{result.extracted_text}</p>
                </div>
              )}
              <div className="mt-4">
                <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">Recommendations</p>
                <ul className="space-y-1.5">
                  {result.recommendations?.map((r: string, i: number) => (
                    <li key={i} className="flex items-start gap-2 text-sm text-gray-700">
                      <CheckCircle className="w-4 h-4 text-teal-500 mt-0.5 flex-shrink-0" />{r}
                    </li>
                  ))}
                </ul>
              </div>
            </div>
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
                <h3 className="font-bold text-gray-900 mb-3 flex items-center gap-2">
                  💚 Lifestyle Tips
                </h3>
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
            <div className="text-xs text-gray-400 p-3 bg-gray-50 rounded-xl border border-gray-100 leading-relaxed">{result.disclaimer}</div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
