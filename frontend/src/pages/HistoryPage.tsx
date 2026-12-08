import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Clock, Eye, Trash2, ChevronDown, ChevronUp, AlertTriangle } from 'lucide-react'
import toast from 'react-hot-toast'
import { historyService } from '../services'
import UrgencyBadge from '../components/UrgencyBadge'
import Spinner from '../components/Spinner'
import { formatDate, getAssessmentTypeLabel, truncate } from '../utils/helpers'

export default function HistoryPage() {
  const [assessments, setAssessments] = useState<any[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)
  const [skip, setSkip] = useState(0)
  const [expanded, setExpanded] = useState<string | null>(null)
  const [deleting, setDeleting] = useState<string | null>(null)
  const LIMIT = 10

  const load = async (s = 0) => {
    setLoading(true)
    try {
      const res = await historyService.list(LIMIT, s)
      setAssessments(prev => s === 0 ? res.data.assessments : [...prev, ...res.data.assessments])
      setTotal(res.data.total)
      setSkip(s + LIMIT)
    } catch { toast.error('Failed to load history.') }
    finally { setLoading(false) }
  }

  useEffect(() => { load(0) }, [])

  const handleDelete = async (id: string) => {
    if (!confirm('Delete this assessment record? This cannot be undone.')) return
    setDeleting(id)
    try {
      await historyService.delete(id)
      setAssessments(prev => prev.filter(a => a.id !== id))
      setTotal(t => t - 1)
      toast.success('Assessment deleted.')
    } catch { toast.error('Failed to delete.') }
    finally { setDeleting(null) }
  }

  const typeColors: Record<string, string> = {
    symptom: 'bg-teal-100 text-teal-700',
    image: 'bg-blue-100 text-blue-700',
    vital: 'bg-emerald-100 text-emerald-700',
    multimodal: 'bg-purple-100 text-purple-700',
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="section-heading flex items-center gap-2"><Clock className="w-6 h-6 text-amber-600" /> Health History</h1>
        <p className="section-subheading">{total} assessment{total !== 1 ? 's' : ''} recorded.</p>
      </div>

      {loading && assessments.length === 0 ? (
        <div className="flex justify-center py-16"><Spinner size="lg" /></div>
      ) : assessments.length === 0 ? (
        <div className="card text-center py-16 text-gray-400">
          <Clock className="w-12 h-12 mx-auto mb-3 opacity-30" />
          <p className="font-medium">No assessments yet.</p>
          <p className="text-sm mt-1">Use the symptom checker or medical image analysis to get started.</p>
        </div>
      ) : (
        <div className="space-y-3">
          {assessments.map((a) => (
            <motion.div key={a.id} layout initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className="card">
              <div className="flex items-start gap-3 flex-wrap">
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 flex-wrap mb-1">
                    <span className={`text-xs font-semibold px-2.5 py-1 rounded-full ${typeColors[a.assessment_type] ?? 'bg-gray-100 text-gray-600'}`}>
                      {getAssessmentTypeLabel(a.assessment_type)}
                    </span>
                    <UrgencyBadge urgency={a.urgency} size="sm" />
                    <span className="text-xs text-gray-400 ml-auto">{formatDate(a.created_at)}</span>
                  </div>
                  <p className="text-sm text-gray-700 font-medium">{truncate(a.summary ?? '', 80)}</p>
                </div>
                <div className="flex items-center gap-2">
                  <button onClick={() => setExpanded(expanded === a.id ? null : a.id)}
                    className="btn-secondary !px-3 !py-2 flex items-center gap-1 text-xs">
                    {expanded === a.id ? <ChevronUp className="w-3.5 h-3.5" /> : <Eye className="w-3.5 h-3.5" />}
                    {expanded === a.id ? 'Hide' : 'View'}
                  </button>
                  <button onClick={() => handleDelete(a.id)} disabled={deleting === a.id}
                    className="btn-danger !px-3 !py-2 text-xs flex items-center gap-1">
                    {deleting === a.id ? <Spinner size="sm" /> : <Trash2 className="w-3.5 h-3.5" />}
                  </button>
                </div>
              </div>

              <AnimatePresence>
                {expanded === a.id && (
                  <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }}
                    className="overflow-hidden mt-4 pt-4 border-t border-gray-100 space-y-3">
                    {a.findings && (
                      <div>
                        <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-1">Findings</p>
                        <p className="text-sm text-gray-700">{a.findings}</p>
                      </div>
                    )}
                    {a.explanation && (
                      <div>
                        <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-1">Explanation</p>
                        <p className="text-sm text-gray-600 leading-relaxed">{a.explanation}</p>
                      </div>
                    )}
                    {a.precautions?.length > 0 && (
                      <div className="bg-orange-50 rounded-xl p-3 border border-orange-100">
                        <p className="text-xs font-semibold text-orange-700 uppercase tracking-wide mb-1">Precaution Measures</p>
                        <ul className="space-y-1">
                          {a.precautions.map((p: string, i: number) => (
                            <li key={i} className="text-sm text-gray-700 flex items-start gap-1.5">
                              <span className="text-orange-500 mt-0.5">•</span>{p}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                    {a.recommendations?.length > 0 && (
                      <div>
                        <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-1">Recommendations</p>
                        <ul className="space-y-1">
                          {a.recommendations.map((r: string, i: number) => (
                            <li key={i} className="text-sm text-gray-600 flex items-start gap-1.5">
                              <span className="text-teal-500 mt-0.5">•</span>{r}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                    {a.when_to_seek_care && (
                      <div className="bg-blue-50 rounded-xl p-3 border border-blue-100">
                        <p className="text-xs font-semibold text-blue-700 mb-1">When to seek care:</p>
                        <p className="text-sm text-blue-600">{a.when_to_seek_care}</p>
                      </div>
                    )}
                  </motion.div>
                )}
              </AnimatePresence>
            </motion.div>
          ))}

          {assessments.length < total && (
            <button onClick={() => load(skip)} disabled={loading} className="btn-secondary w-full flex items-center justify-center gap-2">
              {loading ? <Spinner size="sm" /> : null}
              Load more
            </button>
          )}
        </div>
      )}
    </div>
  )
}
