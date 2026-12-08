import React from 'react'

interface Props { size?: 'sm' | 'md' | 'lg'; className?: string }

export default function Spinner({ size = 'md', className = '' }: Props) {
  const sz = { sm: 'w-4 h-4', md: 'w-7 h-7', lg: 'w-10 h-10' }[size]
  return (
    <div className={`${sz} border-2 border-teal-200 border-t-teal-600 rounded-full animate-spin ${className}`} />
  )
}
