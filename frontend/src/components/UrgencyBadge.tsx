import React from 'react'
import { getUrgencyBadgeClass, getUrgencyIcon } from '../utils/helpers'

interface Props {
  urgency: 'LOW' | 'MEDIUM' | 'HIGH'
  size?: 'sm' | 'md' | 'lg'
}

export default function UrgencyBadge({ urgency, size = 'md' }: Props) {
  const cls = getUrgencyBadgeClass(urgency)
  const icon = getUrgencyIcon(urgency)
  const textSize = size === 'sm' ? 'text-xs' : size === 'lg' ? 'text-sm font-bold px-4 py-1.5' : ''
  return (
    <span className={`${cls} ${textSize}`}>
      <span>{icon}</span>
      {urgency}
    </span>
  )
}
