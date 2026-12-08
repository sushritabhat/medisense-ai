import React, { useState } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  Stethoscope,
  Brain,
  Shield,
  Globe,
  Activity,
  ImageIcon,
  Layers,
  ChevronRight,
  X,
  Menu,
  AlertTriangle,
  Zap,
  Lock,
} from 'lucide-react'

const fadeUp = {
  hidden: { opacity: 0, y: 32 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.6 } },
}

const staggerContainer = {
  hidden: {},
  visible: { transition: { staggerChildren: 0.15 } },
}

export default function LandingPage() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)

  const features = [
    {
      icon: Brain,
      title: 'AI-Powered Analysis',
      desc: 'State-of-the-art machine learning models analyze your symptoms and provide preliminary health insights.',
      color: 'text-blue-500 bg-blue-50',
    },
    {
      icon: Layers,
      title: 'Multimodal Fusion',
      desc: 'Combine symptoms, medical images, and vital signs for a comprehensive health picture.',
      color: 'text-teal-500 bg-teal-50',
    },
    {
      icon: Activity,
      title: 'Urgency Classification',
      desc: 'Know when to seek immediate care with our LOW/MEDIUM/HIGH urgency system.',
      color: 'text-emerald-500 bg-emerald-50',
    },
    {
      icon: Zap,
      title: 'Explainable AI',
      desc: 'Understand why the AI reached its conclusions with feature importance charts and plain-language explanations.',
      color: 'text-amber-500 bg-amber-50',
    },
    {
      icon: Lock,
      title: 'Secure & Private',
      desc: 'Your health data is encrypted and never sold. Full control over your data with one-click deletion.',
      color: 'text-purple-500 bg-purple-50',
    },
    {
      icon: Globe,
      title: 'Multilingual Support',
      desc: 'Available in English, Hindi, and Kannada so everyone can access AI health insights.',
      color: 'text-pink-500 bg-pink-50',
    },
  ]

  const steps = [
    {
      icon: Stethoscope,
      step: '01',
      title: 'Describe Symptoms',
      desc: 'Enter your symptoms in natural language. Rate severity and duration.',
    },
    {
      icon: ImageIcon,
      step: '02',
      title: 'Upload Image',
      desc: 'Optionally upload skin photos, X-rays, or prescription images for deeper analysis.',
    },
    {
      icon: Activity,
      step: '03',
      title: 'Enter Vitals',
      desc: 'Add temperature, heart rate, blood pressure, and SpO2 readings for comprehensive assessment.',
    },
  ]

  return (
    <div className="min-h-screen bg-white">
      {/* Navbar */}
      <nav className="sticky top-0 z-50 bg-white/90 backdrop-blur-md border-b border-gray-100 shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-2">
              <div className="w-9 h-9 rounded-xl gradient-teal flex items-center justify-center">
                <Stethoscope className="w-5 h-5 text-white" />
              </div>
              <span className="font-bold text-gray-900 text-lg">MediSense-AI</span>
            </div>

            {/* Desktop nav */}
            <div className="hidden md:flex items-center gap-4">
              <a href="#features" className="text-gray-600 hover:text-teal-600 text-sm font-medium transition-colors">
                Features
              </a>
              <a href="#how-it-works" className="text-gray-600 hover:text-teal-600 text-sm font-medium transition-colors">
                How It Works
              </a>
              <a href="#privacy" className="text-gray-600 hover:text-teal-600 text-sm font-medium transition-colors">
                Privacy
              </a>
              <Link
                to="/login"
                className="text-teal-600 hover:text-teal-700 text-sm font-semibold transition-colors"
              >
                Sign In
              </Link>
              <Link to="/register" className="btn-primary text-sm py-2 px-4">
                Get Started
              </Link>
            </div>

            {/* Mobile hamburger */}
            <button
              className="md:hidden text-gray-600"
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            >
              {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
            </button>
          </div>
        </div>

        {/* Mobile menu */}
        {mobileMenuOpen && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            className="md:hidden border-t border-gray-100 bg-white px-4 py-4 space-y-3"
          >
            <a href="#features" className="block text-gray-600 hover:text-teal-600 text-sm font-medium py-1">Features</a>
            <a href="#how-it-works" className="block text-gray-600 hover:text-teal-600 text-sm font-medium py-1">How It Works</a>
            <a href="#privacy" className="block text-gray-600 hover:text-teal-600 text-sm font-medium py-1">Privacy</a>
            <Link to="/login" className="block text-teal-600 font-semibold text-sm py-1">Sign In</Link>
            <Link to="/register" className="btn-primary text-sm py-2 px-4 inline-block">Get Started</Link>
          </motion.div>
        )}
      </nav>

      {/* Hero */}
      <section className="relative overflow-hidden py-20 lg:py-32">
        <div className="absolute inset-0 bg-gradient-to-br from-teal-50 via-white to-emerald-50" />
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            <motion.div
              initial={{ opacity: 0, x: -40 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.7 }}
            >
              <span className="inline-block text-xs font-semibold text-teal-600 bg-teal-50 border border-teal-200 rounded-full px-3 py-1 mb-6">
                🏥 AI-Powered Healthcare Assistant
              </span>
              <h1 className="text-4xl lg:text-5xl xl:text-6xl font-bold text-gray-900 leading-tight mb-6">
                Your Health,{' '}
                <span className="text-transparent bg-clip-text bg-gradient-to-r from-teal-600 to-emerald-500">
                  Understood.
                </span>
                <br />
                Your Care,{' '}
                <span className="text-transparent bg-clip-text bg-gradient-to-r from-teal-600 to-emerald-500">
                  Empowered.
                </span>
              </h1>
              <p className="text-lg text-gray-600 leading-relaxed mb-8">
                MediSense-AI combines symptom analysis, medical image recognition, and vital sign
                monitoring with advanced AI to give you preliminary health insights — anytime,
                anywhere, in your language.
              </p>
              <div className="flex flex-col sm:flex-row gap-4">
                <Link to="/register" className="btn-primary flex items-center justify-center gap-2">
                  Get Started Free
                  <ChevronRight className="w-4 h-4" />
                </Link>
                <Link to="/login" className="btn-secondary flex items-center justify-center gap-2">
                  Sign In
                </Link>
              </div>
              <p className="text-xs text-gray-400 mt-4">
                Free to use · No credit card required · Educational purposes only
              </p>
            </motion.div>

            {/* Hero visual */}
            <motion.div
              initial={{ opacity: 0, x: 40 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.7, delay: 0.2 }}
              className="hidden lg:block"
            >
              <div className="relative">
                <div className="gradient-teal rounded-3xl p-8 shadow-2xl">
                  <div className="grid grid-cols-2 gap-4">
                    {[
                      { icon: Stethoscope, label: 'Symptom Analysis', value: 'Active' },
                      { icon: ImageIcon, label: 'Image Analysis', value: 'Ready' },
                      { icon: Activity, label: 'Vital Monitor', value: 'Normal' },
                      { icon: Brain, label: 'AI Assessment', value: 'LOW Risk' },
                    ].map(({ icon: Icon, label, value }) => (
                      <div key={label} className="bg-white/15 rounded-2xl p-4">
                        <Icon className="w-6 h-6 text-white mb-2" />
                        <p className="text-white/70 text-xs">{label}</p>
                        <p className="text-white font-semibold text-sm">{value}</p>
                      </div>
                    ))}
                  </div>
                  <div className="mt-4 bg-white/15 rounded-2xl p-4">
                    <p className="text-white/70 text-xs mb-1">AI Confidence</p>
                    <div className="w-full bg-white/20 rounded-full h-2">
                      <div className="bg-white rounded-full h-2 w-4/5" />
                    </div>
                    <p className="text-white text-xs mt-1">82% — High Confidence</p>
                  </div>
                </div>

                {/* Floating badges */}
                <div className="absolute -top-4 -right-4 bg-white rounded-2xl shadow-lg p-3 flex items-center gap-2">
                  <span className="text-2xl">✅</span>
                  <div>
                    <p className="text-xs text-gray-500">Urgency</p>
                    <p className="text-sm font-bold text-emerald-500">LOW</p>
                  </div>
                </div>
                <div className="absolute -bottom-4 -left-4 bg-white rounded-2xl shadow-lg p-3 flex items-center gap-2">
                  <Shield className="w-6 h-6 text-teal-500" />
                  <div>
                    <p className="text-xs text-gray-500">Data</p>
                    <p className="text-sm font-bold text-teal-600">Encrypted</p>
                  </div>
                </div>
              </div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="py-20 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <motion.div
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
            variants={fadeUp}
            className="text-center mb-12"
          >
            <h2 className="section-heading text-3xl lg:text-4xl mb-4">How It Works</h2>
            <p className="section-subheading max-w-2xl mx-auto">
              Three simple steps to get AI-assisted health insights
            </p>
          </motion.div>

          <motion.div
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
            variants={staggerContainer}
            className="grid md:grid-cols-3 gap-8"
          >
            {steps.map(({ icon: Icon, step, title, desc }) => (
              <motion.div key={step} variants={fadeUp} className="card p-8 text-center group hover:shadow-lg transition-shadow">
                <div className="relative inline-flex mb-6">
                  <div className="w-16 h-16 rounded-2xl gradient-teal flex items-center justify-center group-hover:scale-110 transition-transform">
                    <Icon className="w-8 h-8 text-white" />
                  </div>
                  <span className="absolute -top-2 -right-2 w-6 h-6 rounded-full bg-teal-100 text-teal-700 text-xs font-bold flex items-center justify-center">
                    {step}
                  </span>
                </div>
                <h3 className="text-lg font-bold text-gray-900 mb-3">{title}</h3>
                <p className="text-gray-600 text-sm leading-relaxed">{desc}</p>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <motion.div
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
            variants={fadeUp}
            className="text-center mb-12"
          >
            <h2 className="section-heading text-3xl lg:text-4xl mb-4">Powerful Features</h2>
            <p className="section-subheading max-w-2xl mx-auto">
              Everything you need for preliminary AI health assessment
            </p>
          </motion.div>

          <motion.div
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
            variants={staggerContainer}
            className="grid md:grid-cols-2 lg:grid-cols-3 gap-6"
          >
            {features.map(({ icon: Icon, title, desc, color }) => (
              <motion.div key={title} variants={fadeUp} className="card p-6 group hover:shadow-lg transition-all hover:-translate-y-1">
                <div className={`w-12 h-12 rounded-xl ${color} flex items-center justify-center mb-4 group-hover:scale-110 transition-transform`}>
                  <Icon className="w-6 h-6" />
                </div>
                <h3 className="font-bold text-gray-900 mb-2">{title}</h3>
                <p className="text-gray-600 text-sm leading-relaxed">{desc}</p>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </section>

      {/* Privacy & Security */}
      <section id="privacy" className="py-20 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <motion.div
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
            variants={fadeUp}
            className="grid lg:grid-cols-2 gap-12 items-center"
          >
            <div>
              <h2 className="section-heading text-3xl lg:text-4xl mb-6">Privacy & Security First</h2>
              <p className="text-gray-600 leading-relaxed mb-6">
                We take your health data seriously. MediSense-AI is built with privacy at its core.
              </p>
              <ul className="space-y-4">
                {[
                  { icon: Lock, text: 'All data encrypted in transit and at rest' },
                  { icon: Shield, text: 'JWT-based authentication — your sessions are secure' },
                  { icon: X, text: 'No data selling — ever. Your health is not a product.' },
                  { icon: Zap, text: 'One-click account and data deletion' },
                ].map(({ icon: Icon, text }) => (
                  <li key={text} className="flex items-start gap-3">
                    <div className="w-7 h-7 rounded-lg bg-teal-100 flex items-center justify-center flex-shrink-0 mt-0.5">
                      <Icon className="w-4 h-4 text-teal-600" />
                    </div>
                    <span className="text-gray-700">{text}</span>
                  </li>
                ))}
              </ul>
            </div>
            <div className="gradient-teal rounded-3xl p-10 text-center shadow-xl">
              <Shield className="w-20 h-20 text-white mx-auto mb-4" />
              <h3 className="text-white text-2xl font-bold mb-2">Your Data, Your Control</h3>
              <p className="text-teal-100">
                Access, export, or delete your health data at any time from the Settings page.
              </p>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Medical Disclaimer */}
      <section className="py-10">
        <div className="max-w-4xl mx-auto px-4">
          <div className="bg-amber-50 border border-amber-200 rounded-2xl p-6">
            <div className="flex items-start gap-3">
              <AlertTriangle className="w-6 h-6 text-amber-500 flex-shrink-0 mt-0.5" />
              <div>
                <h3 className="font-bold text-amber-800 mb-2">Important Medical Disclaimer</h3>
                <p className="text-amber-700 text-sm leading-relaxed">
                  MediSense-AI provides preliminary AI-assisted health information for educational
                  and informational purposes only. It is not a medical diagnosis and does not replace
                  a qualified healthcare professional. Always seek professional medical advice for
                  any health concerns. <strong>For medical emergencies, contact local emergency
                  services immediately (call 112 in India).</strong>
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid md:grid-cols-3 gap-8 mb-8">
            <div>
              <div className="flex items-center gap-2 mb-4">
                <Stethoscope className="w-6 h-6 text-teal-400" />
                <span className="text-white font-bold text-lg">MediSense-AI</span>
              </div>
              <p className="text-gray-400 text-sm leading-relaxed">
                AI-powered health insights for educational purposes. Not a substitute for professional medical care.
              </p>
            </div>
            <div>
              <h4 className="text-white font-semibold mb-4">Quick Links</h4>
              <ul className="space-y-2 text-gray-400 text-sm">
                <li><Link to="/register" className="hover:text-teal-400 transition-colors">Get Started</Link></li>
                <li><Link to="/login" className="hover:text-teal-400 transition-colors">Sign In</Link></li>
                <li><a href="#features" className="hover:text-teal-400 transition-colors">Features</a></li>
                <li><a href="#how-it-works" className="hover:text-teal-400 transition-colors">How It Works</a></li>
              </ul>
            </div>
            <div>
              <h4 className="text-white font-semibold mb-4">Languages</h4>
              <ul className="space-y-2 text-gray-400 text-sm">
                <li>🇬🇧 English</li>
                <li>🇮🇳 हिंदी (Hindi)</li>
                <li>🇮🇳 ಕನ್ನಡ (Kannada)</li>
              </ul>
            </div>
          </div>
          <div className="border-t border-gray-800 pt-6 text-center text-gray-500 text-xs">
            <p>© {new Date().getFullYear()} MediSense-AI. For educational purposes only. Not a medical device.</p>
          </div>
        </div>
      </footer>
    </div>
  )
}
