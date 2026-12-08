import React, { useState } from 'react'
import { AlertTriangle, X } from 'lucide-react'

export default function DisclaimerBanner() {
  const [visible, setVisible] = useState(() => !sessionStorage.getItem('disclaimer_closed'))

  if (!visible) return null

  return (
    <div className="flex items-start gap-3 bg-amber-50 border-b border-amber-200 px-4 py-3 text-sm text-amber-800">
      <AlertTriangle className="w-4 h-4 mt-0.5 flex-shrink-0 text-amber-600" />
      <p className="flex-1 leading-snug">
        <strong>Disclaimer:</strong> MediSense-AI provides preliminary AI-assisted health information for educational purposes only.
        It is not a medical diagnosis and does not replace a qualified healthcare professional.
        For emergencies, call emergency services immediately.
      </p>
      <button
        onClick={() => { setVisible(false); sessionStorage.setItem('disclaimer_closed', '1') }}
        className="text-amber-600 hover:text-amber-800 flex-shrink-0"
      >
        <X className="w-4 h-4" />
      </button>
    </div>
  )
}
