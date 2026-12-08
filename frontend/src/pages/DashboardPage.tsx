import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Stethoscope, ImageIcon, Layers, MessageCircle, Clock, CheckCircle } from 'lucide-react'
import { dashboardService } from '../services'
import { useAuth } from '../context/AuthContext'
import UrgencyBadge from '../components/UrgencyBadge'
import Spinner from '../components/Spinner'
import { formatDate, getAssessmentTypeLabel, truncate } from '../utils/helpers'

const quickActions = [
  { to: '/symptoms', icon: Stethoscope, label: 'Analyse Symptoms', color: 'bg-teal-50 text-teal-700 border-teal-200', iconColor: 'text-teal-600' },
  { to: '/image-analysis', icon: ImageIcon, label: 'Upload Medical Image', color: 'bg-blue-50 text-blue-700 border-blue-200', iconColor: 'text-blue-600' },
  { to: '/multimodal', icon: Layers, label: 'Full Assessment', color: 'bg-purple-50 text-purple-700 border-purple-200', iconColor: 'text-purple-600' },
  { to: '/chat', icon: MessageCircle, label: 'AI Health Chat', color: 'bg-indigo-50 text-indigo-700 border-indigo-200', iconColor: 'text-indigo-600' },
  { to: '/history', icon: Clock, label: 'View History', color: 'bg-amber-50 text-amber-700 border-amber-200', iconColor: 'text-amber-600' },
]

export default function DashboardPage() {
  const { user } = useAuth()
  const [data, setData] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    dashboardService.get().then(r => setData(r.data)).catch(() => setData(null)).finally(() => setLoading(false))
  }, [])

  if (loading) return (
    <div className="flex items-center justify-center h-64">
      <div className="text-center">
        <Spinner size="lg" className="mx-auto mb-3" />
        <p className="text-gray-500 text-sm">Loading your health dashboard…</p>
      </div>
    </div>
  )

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* Welcome */}
      <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} className="card gradient-teal border-teal-100">
        <div className="flex items-center justify-between flex-wrap gap-4">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Welcome back, {user?.name?.split(' ')[0]} 👋</h1>
            <p className="text-gray-500 mt-1">Your AI health assistant is ready. What would you like to check today?</p>
          </div>
          <div className="flex gap-3 flex-wrap">
            <div className="text-center bg-white rounded-xl px-4 py-3 shadow-sm border border-teal-100">
              <div className="text-2xl font-bold text-teal-700">{data?.total_assessments ?? 0}</div>
              <div className="text-xs text-gray-500 mt-0.5">Assessments</div>
            </div>
            {data?.latest_urgency && (
              <div className="text-center bg-white rounded-xl px-4 py-3 shadow-sm border border-teal-100">
                <UrgencyBadge urgency={data.latest_urgency} size="lg" />
                <div className="text-xs text-gray-500 mt-1">Latest</div>
              </div>
            )}
          </div>
        </div>
      </motion.div>

      {/* Quick Actions */}
      <div>
        <h2 className="section-heading mb-4">Quick Actions</h2>
        <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
          {quickActions.map(({ to, icon: Icon, label, color, iconColor }, i) => (
            <motion.div key={to} initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.05 }}>
              <Link to={to} className={`card border flex flex-col items-center gap-3 py-5 text-center hover:shadow-md transition-all ${color}`}>
                <div className={`w-10 h-10 rounded-xl bg-white/60 flex items-center justify-center ${iconColor}`}>
                  <Icon className="w-5 h-5" />
                </div>
                <span className="text-sm font-semibold leading-tight">{label}</span>
              </Link>
            </motion.div>
          ))}
        </div>
      </div>
      {/* Recent Assessments */}
      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <h2 className="font-bold text-gray-900">Recent Assessments</h2>
          <Link to="/history" className="text-sm text-teal-600 hover:underline">View all</Link>
        </div>
        {!data?.recent_assessments?.length ? (
          <div className="text-center py-8 text-gray-400">
            <Stethoscope className="w-10 h-10 mx-auto mb-2 opacity-30" />
            <p className="text-sm">No assessments yet. Try the symptom checker!</p>
          </div>
        ) : (
          <div className="space-y-3">
            {data.recent_assessments.map((a: any) => (
              <div key={a.id} className="flex items-start gap-3 p-3 bg-gray-50 rounded-xl">
                <UrgencyBadge urgency={a.urgency} size="sm" />
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-gray-800">{getAssessmentTypeLabel(a.assessment_type)}</p>
                  <p className="text-xs text-gray-500 truncate">{truncate(a.summary ?? '', 60)}</p>
                  <p className="text-xs text-gray-400 mt-0.5">{formatDate(a.created_at)}</p>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Health Tips */}
      {data?.tips?.length > 0 && (
        <div className="card">
          <h2 className="font-bold text-gray-900 mb-3">💡 Preventive Health Tips</h2>
          <div className="grid sm:grid-cols-2 gap-2">
            {data.tips.map((tip: string, i: number) => (
              <div key={i} className="flex items-start gap-2 p-3 bg-teal-50 rounded-xl">
                <CheckCircle className="w-4 h-4 text-teal-600 mt-0.5 flex-shrink-0" />
                <span className="text-sm text-gray-700">{tip}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
