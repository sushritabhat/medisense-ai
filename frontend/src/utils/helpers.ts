export function formatDate(date: string | Date): string {
  const d = typeof date === 'string' ? new Date(date) : date
  return d.toLocaleDateString('en-IN', {
    day: '2-digit', month: 'short', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
  })
}

export function getUrgencyColor(urgency: 'LOW' | 'MEDIUM' | 'HIGH'): string {
  return { LOW: 'text-green-600', MEDIUM: 'text-amber-600', HIGH: 'text-red-600' }[urgency]
}

export function getUrgencyBgColor(urgency: 'LOW' | 'MEDIUM' | 'HIGH'): string {
  return { LOW: 'bg-green-50 border-green-200', MEDIUM: 'bg-amber-50 border-amber-200', HIGH: 'bg-red-50 border-red-200' }[urgency]
}

export function getUrgencyBadgeClass(urgency: 'LOW' | 'MEDIUM' | 'HIGH'): string {
  return { LOW: 'badge-low', MEDIUM: 'badge-medium', HIGH: 'badge-high' }[urgency]
}

export function getUrgencyIcon(urgency: 'LOW' | 'MEDIUM' | 'HIGH'): string {
  return { LOW: '✅', MEDIUM: '⚠️', HIGH: '🚨' }[urgency]
}

export function truncate(str: string, n: number): string {
  return str.length > n ? str.slice(0, n) + '…' : str
}

export function classNames(...classes: (string | false | undefined | null)[]): string {
  return classes.filter(Boolean).join(' ')
}

export function getAssessmentTypeLabel(type: string): string {
  return { symptom: 'Symptom Analysis', image: 'Image Analysis', vital: 'Vital Signs', multimodal: 'Full Assessment' }[type] ?? type
}
