import React, { useState } from 'react'
import { Settings, User, Shield, Globe, Trash2, Save } from 'lucide-react'
import toast from 'react-hot-toast'
import { useAuth } from '../context/AuthContext'
import { useLanguage } from '../context/LanguageContext'
import { authService } from '../services'
import Spinner from '../components/Spinner'
import { useNavigate } from 'react-router-dom'

type Tab = 'profile' | 'language' | 'privacy'

export default function SettingsPage() {
  const { user, logout, updateUser } = useAuth()
  const { language, setLanguage } = useLanguage()
  const navigate = useNavigate()
  const [tab, setTab] = useState<Tab>('profile')
  const [loading, setLoading] = useState(false)
  const [form, setForm] = useState({ name: user?.name ?? '', age: user?.age?.toString() ?? '', gender: user?.gender ?? '' })

  const handleSave = async () => {
    setLoading(true)
    try {
      await authService.updateProfile({ name: form.name, age: form.age ? parseInt(form.age) : undefined, gender: form.gender || undefined, language })
      updateUser({ name: form.name, age: form.age ? parseInt(form.age) : undefined, gender: form.gender || undefined, language })
      toast.success('Profile updated!')
    } catch { toast.error('Failed to save profile.') }
    finally { setLoading(false) }
  }

  const handleDeleteAccount = async () => {
    if (!confirm('This will permanently delete your account and all health data. This cannot be undone. Continue?')) return
    if (!confirm('Final confirmation: Delete all my MediSense-AI data?')) return
    try {
      await authService.deleteAccount()
      logout()
      navigate('/')
      toast.success('Account deleted.')
    } catch { toast.error('Failed to delete account.') }
  }

  const TABS: { key: Tab; label: string; icon: typeof User }[] = [
    { key: 'profile', label: 'Profile', icon: User },
    { key: 'language', label: 'Language', icon: Globe },
    { key: 'privacy', label: 'Privacy', icon: Shield },
  ]

  const LANGUAGES = [
    { code: 'en' as const, label: 'English', flag: '🇬🇧' },
    { code: 'hi' as const, label: 'हिंदी (Hindi)', flag: '🇮🇳' },
    { code: 'kn' as const, label: 'ಕನ್ನಡ (Kannada)', flag: '🇮🇳' },
  ]

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <div>
        <h1 className="section-heading flex items-center gap-2"><Settings className="w-6 h-6 text-gray-600" /> Settings</h1>
        <p className="section-subheading">Manage your profile, language, and privacy preferences.</p>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-gray-200">
        {TABS.map(({ key, label, icon: Icon }) => (
          <button key={key} onClick={() => setTab(key)}
            className={`flex items-center gap-2 px-4 py-2.5 text-sm font-medium border-b-2 transition-colors ${tab === key ? 'border-teal-600 text-teal-700' : 'border-transparent text-gray-500 hover:text-gray-700'}`}>
            <Icon className="w-4 h-4" />{label}
          </button>
        ))}
      </div>

      {tab === 'profile' && (
        <div className="card space-y-4">
          <div className="flex items-center gap-4 mb-2">
            <div className="w-14 h-14 bg-teal-600 rounded-full flex items-center justify-center text-white text-2xl font-bold">
              {user?.name?.charAt(0).toUpperCase()}
            </div>
            <div>
              <p className="font-semibold text-gray-900">{user?.name}</p>
              <p className="text-sm text-gray-500">{user?.email}</p>
            </div>
          </div>
          <div>
            <label className="label">Full Name</label>
            <input value={form.name} onChange={e => setForm(f => ({ ...f, name: e.target.value }))} className="input-field" />
          </div>
          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="label">Age</label>
              <input type="number" min={1} max={120} value={form.age} onChange={e => setForm(f => ({ ...f, age: e.target.value }))} placeholder="Optional" className="input-field" />
            </div>
            <div>
              <label className="label">Gender</label>
              <select value={form.gender} onChange={e => setForm(f => ({ ...f, gender: e.target.value }))} className="input-field">
                <option value="">Prefer not to say</option>
                <option value="male">Male</option>
                <option value="female">Female</option>
                <option value="other">Other</option>
              </select>
            </div>
          </div>
          <button onClick={handleSave} disabled={loading} className="btn-primary flex items-center gap-2">
            {loading ? <Spinner size="sm" /> : <Save className="w-4 h-4" />}
            Save Changes
          </button>
        </div>
      )}

      {tab === 'language' && (
        <div className="card space-y-3">
          <p className="text-sm text-gray-600 mb-4">Choose your preferred language for the interface and AI assistant responses.</p>
          {LANGUAGES.map(({ code, label, flag }) => (
            <label key={code} className={`flex items-center gap-3 p-3 rounded-xl border-2 cursor-pointer transition-all ${language === code ? 'border-teal-500 bg-teal-50' : 'border-gray-200 hover:border-gray-300'}`}>
              <input type="radio" name="language" value={code} checked={language === code}
                onChange={() => { setLanguage(code); updateUser({ language: code }) }} className="accent-teal-600" />
              <span className="text-xl">{flag}</span>
              <span className="font-medium text-gray-800">{label}</span>
              {language === code && <span className="ml-auto text-teal-600 text-sm font-semibold">Selected</span>}
            </label>
          ))}
        </div>
      )}

      {tab === 'privacy' && (
        <div className="card space-y-5">
          <div className="bg-blue-50 rounded-xl p-4 border border-blue-100">
            <h3 className="font-semibold text-blue-900 mb-2">Your Privacy</h3>
            <ul className="space-y-1.5 text-sm text-blue-800">
              <li>• Your health data is stored securely in your personal account</li>
              <li>• We do not share your data with third parties</li>
              <li>• All communication is encrypted in transit</li>
              <li>• You can delete your data at any time</li>
              <li>• AI analysis is performed server-side — images are not stored permanently</li>
            </ul>
          </div>
          <div className="border-t border-gray-100 pt-4">
            <h3 className="font-semibold text-red-700 mb-2 flex items-center gap-2"><Trash2 className="w-4 h-4" /> Delete Account</h3>
            <p className="text-sm text-gray-500 mb-3">This will permanently delete your account and all associated health assessments, vital records, and chat history. This action cannot be undone.</p>
            <button onClick={handleDeleteAccount} className="btn-danger flex items-center gap-2">
              <Trash2 className="w-4 h-4" /> Delete My Account & Data
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
