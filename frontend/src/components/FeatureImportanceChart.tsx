import React from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts'

interface Props {
  data: Record<string, number>
  title?: string
}

export default function FeatureImportanceChart({ data, title = 'Feature Importance' }: Props) {
  const chartData = Object.entries(data)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 8)
    .map(([name, value]) => ({ name: name.length > 22 ? name.slice(0, 22) + '…' : name, value: parseFloat(value.toFixed(3)) }))

  if (!chartData.length) return null

  const colors = ['#0d9488', '#14b8a6', '#10b981', '#059669', '#3b82f6', '#6366f1', '#f59e0b', '#ef4444']

  return (
    <div className="card mt-4">
      <h3 className="text-sm font-semibold text-gray-700 mb-3">{title}</h3>
      <ResponsiveContainer width="100%" height={Math.max(120, chartData.length * 36)}>
        <BarChart layout="vertical" data={chartData} margin={{ left: 10, right: 20, top: 4, bottom: 4 }}>
          <XAxis type="number" domain={[0, 1]} tickFormatter={(v) => v.toFixed(1)} tick={{ fontSize: 11 }} />
          <YAxis type="category" dataKey="name" width={150} tick={{ fontSize: 11 }} />
          <Tooltip formatter={(v) => [typeof v === 'number' ? v.toFixed(3) : v, 'Score']} />
          <Bar dataKey="value" radius={[0, 4, 4, 0]}>
            {chartData.map((_, i) => <Cell key={i} fill={colors[i % colors.length]} />)}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}
