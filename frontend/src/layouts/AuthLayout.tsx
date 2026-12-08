import React from 'react'
import { Stethoscope, Shield, Brain, Activity } from 'lucide-react'

interface Props { children: React.ReactNode; title: string; subtitle: string }

export default function AuthLayout({ children, title, subtitle }: Props) {
  return (
    <div className="min-h-screen flex">
      {/* Left branding panel */}
      <div className="hidden lg:flex flex-col justify-between w-1/2 bg-gradient-to-br from-teal-600 via-teal-700 to-emerald-800 p-12">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-white/20 rounded-xl flex items-center justify-center">
            <Stethoscope className="w-6 h-6 text-white" />
          </div>
          <span className="text-white font-bold text-xl">MediSense-AI</span>
        </div>
        <div>
          <h1 className="text-4xl font-bold text-white leading-tight mb-4">
            Your Health,<br />Understood.<br />Your Care,<br />Empowered.
          </h1>
          <p className="text-teal-100 text-lg mb-8">
            AI-powered multimodal healthcare assistant for intelligent symptom analysis and personalized health guidance.
          </p>
          <div className="space-y-3">
            {[
              { icon: Brain, text: 'AI-powered symptom analysis' },
              { icon: Activity, text: 'Real-time vital sign monitoring' },
              { icon: Shield, text: 'Secure & privacy-conscious' },
            ].map(({ icon: Icon, text }) => (
              <div key={text} className="flex items-center gap-3 text-teal-100">
                <div className="w-8 h-8 bg-white/10 rounded-lg flex items-center justify-center flex-shrink-0">
                  <Icon className="w-4 h-4" />
                </div>
                <span className="text-sm">{text}</span>
              </div>
            ))}
          </div>
        </div>
        <p className="text-teal-300 text-xs">
          AI Department Mini-Project · Educational Purpose Only · Not Medical Advice
        </p>
      </div>

      {/* Right form panel */}
      <div className="flex-1 flex items-center justify-center p-6 lg:p-12 bg-gray-50">
        <div className="w-full max-w-md">
          <div className="lg:hidden flex items-center gap-2 mb-8">
            <Stethoscope className="w-7 h-7 text-teal-600" />
            <span className="text-xl font-bold text-gray-900">MediSense-AI</span>
          </div>
          <h2 className="text-2xl font-bold text-gray-900 mb-1">{title}</h2>
          <p className="text-gray-500 mb-8">{subtitle}</p>
          {children}
        </div>
      </div>
    </div>
  )
}
