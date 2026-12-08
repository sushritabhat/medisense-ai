import React, { useState } from 'react'
import { NavLink, useNavigate } from 'react-router-dom'
import {
  LayoutDashboard,
  Stethoscope,
  ImageIcon,
  Layers,
  MessageCircle,
  Clock,
  Settings,
  LogOut,
  Menu,
  X,
  ChevronDown,
} from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'
import { useAuth } from '../context/AuthContext'
import { useLanguage } from '../context/LanguageContext'
import DisclaimerBanner from '../components/DisclaimerBanner'
import { classNames } from '../utils/helpers'

const navItems = [
  { to: '/dashboard', icon: LayoutDashboard, labelKey: 'dashboard' },
  { to: '/symptoms', icon: Stethoscope, labelKey: 'symptoms' },
  { to: '/image-analysis', icon: ImageIcon, labelKey: 'image' },
  { to: '/multimodal', icon: Layers, labelKey: 'multimodal' },
  { to: '/chat', icon: MessageCircle, labelKey: 'chat' },
  { to: '/history', icon: Clock, labelKey: 'history' },
  { to: '/settings', icon: Settings, labelKey: 'settings' },
]

const mobileNavItems = [
  { to: '/dashboard', icon: LayoutDashboard, labelKey: 'dashboard' },
  { to: '/symptoms', icon: Stethoscope, labelKey: 'symptoms' },
  { to: '/multimodal', icon: Layers, labelKey: 'multimodal' },
  { to: '/chat', icon: MessageCircle, labelKey: 'chat' },
  { to: '/history', icon: Clock, labelKey: 'history' },
]

interface AppShellProps {
  children: React.ReactNode
}

export default function AppShell({ children }: AppShellProps) {
  const { user, logout } = useAuth()
  const { language, setLanguage, t } = useLanguage()
  const navigate = useNavigate()
  const [mobileSidebarOpen, setMobileSidebarOpen] = useState(false)
  const [langDropdownOpen, setLangDropdownOpen] = useState(false)

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const languages = [
    { code: 'en' as const, label: 'EN', name: 'English' },
    { code: 'hi' as const, label: 'HI', name: 'हिंदी' },
    { code: 'kn' as const, label: 'KN', name: 'ಕನ್ನಡ' },
  ]

  const SidebarContent = () => (
    <div className="flex flex-col h-full">
      {/* Logo */}
      <div className="flex items-center gap-3 px-6 py-5 border-b border-teal-700/30">
        <div className="w-9 h-9 rounded-xl bg-white/20 flex items-center justify-center">
          <Stethoscope className="w-5 h-5 text-white" />
        </div>
        <div>
          <span className="text-white font-bold text-lg leading-tight">MediSense</span>
          <span className="text-teal-200 font-bold text-lg leading-tight">-AI</span>
        </div>
      </div>

      {/* Nav items */}
      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        {navItems.map(({ to, icon: Icon, labelKey }) => (
          <NavLink
            key={to}
            to={to}
            onClick={() => setMobileSidebarOpen(false)}
            className={({ isActive }) =>
              classNames(isActive ? 'sidebar-link-active' : 'sidebar-link')
            }
          >
            <Icon className="w-5 h-5 flex-shrink-0" />
            <span>{t(labelKey)}</span>
          </NavLink>
        ))}
      </nav>

      {/* User + logout */}
      <div className="px-3 py-4 border-t border-teal-700/30">
        <div className="flex items-center gap-3 px-3 py-2 mb-2">
          <div className="w-9 h-9 rounded-full bg-white/20 flex items-center justify-center text-white font-bold text-sm flex-shrink-0">
            {user?.name?.charAt(0).toUpperCase() ?? 'U'}
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-white text-sm font-medium truncate">{user?.name}</p>
            <p className="text-teal-300 text-xs truncate">{user?.email}</p>
          </div>
        </div>
        <button
          onClick={handleLogout}
          className="sidebar-link w-full text-red-300 hover:text-red-200 hover:bg-red-900/30"
        >
          <LogOut className="w-5 h-5" />
          <span>{t('logout')}</span>
        </button>
      </div>
    </div>
  )

  return (
    <div className="flex h-screen bg-gray-50 overflow-hidden">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:flex flex-col w-72 flex-shrink-0 gradient-teal shadow-xl">
        <SidebarContent />
      </aside>

      {/* Mobile sidebar overlay */}
      <AnimatePresence>
        {mobileSidebarOpen && (
          <>
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="fixed inset-0 bg-black/50 z-40 lg:hidden"
              onClick={() => setMobileSidebarOpen(false)}
            />
            <motion.aside
              initial={{ x: -300 }}
              animate={{ x: 0 }}
              exit={{ x: -300 }}
              transition={{ type: 'spring', damping: 25 }}
              className="fixed left-0 top-0 bottom-0 w-72 gradient-teal shadow-xl z-50 lg:hidden flex flex-col"
            >
              <div className="flex items-center justify-between px-6 py-4">
                <div className="flex items-center gap-2">
                  <Stethoscope className="w-6 h-6 text-white" />
                  <span className="text-white font-bold text-lg">MediSense-AI</span>
                </div>
                <button
                  onClick={() => setMobileSidebarOpen(false)}
                  className="text-white/70 hover:text-white"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>
              <div className="flex-1 overflow-y-auto">
                <SidebarContent />
              </div>
            </motion.aside>
          </>
        )}
      </AnimatePresence>

      {/* Main content area */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        {/* Top header (mobile) */}
        <header className="lg:hidden flex items-center justify-between px-4 py-3 bg-white border-b border-gray-200 shadow-sm flex-shrink-0">
          <button
            onClick={() => setMobileSidebarOpen(true)}
            className="text-gray-600 hover:text-teal-600 p-1"
          >
            <Menu className="w-6 h-6" />
          </button>
          <div className="flex items-center gap-2">
            <Stethoscope className="w-5 h-5 text-teal-600" />
            <span className="font-bold text-gray-800">MediSense-AI</span>
          </div>
          <div className="relative">
            <button
              onClick={() => setLangDropdownOpen(!langDropdownOpen)}
              className="flex items-center gap-1 text-sm text-gray-600 hover:text-teal-600 font-medium"
            >
              {language.toUpperCase()}
              <ChevronDown className="w-3 h-3" />
            </button>
            <AnimatePresence>
              {langDropdownOpen && (
                <motion.div
                  initial={{ opacity: 0, y: -8 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -8 }}
                  className="absolute right-0 top-8 bg-white rounded-xl shadow-lg border border-gray-100 py-1 min-w-[120px] z-50"
                >
                  {languages.map((lang) => (
                    <button
                      key={lang.code}
                      onClick={() => {
                        setLanguage(lang.code)
                        setLangDropdownOpen(false)
                      }}
                      className={classNames(
                        'w-full text-left px-4 py-2 text-sm hover:bg-teal-50 hover:text-teal-700',
                        language === lang.code ? 'text-teal-600 font-semibold bg-teal-50' : 'text-gray-700'
                      )}
                    >
                      {lang.label} – {lang.name}
                    </button>
                  ))}
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        </header>

        {/* Desktop top bar */}
        <header className="hidden lg:flex items-center justify-end gap-4 px-6 py-3 bg-white border-b border-gray-100 shadow-sm flex-shrink-0">
          <div className="relative">
            <button
              onClick={() => setLangDropdownOpen(!langDropdownOpen)}
              className="flex items-center gap-1 text-sm text-gray-600 hover:text-teal-600 font-medium border border-gray-200 rounded-lg px-3 py-1.5"
            >
              🌐 {language.toUpperCase()}
              <ChevronDown className="w-3 h-3" />
            </button>
            <AnimatePresence>
              {langDropdownOpen && (
                <motion.div
                  initial={{ opacity: 0, y: -8 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -8 }}
                  className="absolute right-0 top-10 bg-white rounded-xl shadow-lg border border-gray-100 py-1 min-w-[140px] z-50"
                >
                  {languages.map((lang) => (
                    <button
                      key={lang.code}
                      onClick={() => {
                        setLanguage(lang.code)
                        setLangDropdownOpen(false)
                      }}
                      className={classNames(
                        'w-full text-left px-4 py-2 text-sm hover:bg-teal-50 hover:text-teal-700',
                        language === lang.code ? 'text-teal-600 font-semibold bg-teal-50' : 'text-gray-700'
                      )}
                    >
                      {lang.label} – {lang.name}
                    </button>
                  ))}
                </motion.div>
              )}
            </AnimatePresence>
          </div>

          <div className="flex items-center gap-2 cursor-pointer" onClick={() => navigate('/settings')}>
            <div className="w-8 h-8 rounded-full bg-teal-600 flex items-center justify-center text-white font-bold text-sm">
              {user?.name?.charAt(0).toUpperCase() ?? 'U'}
            </div>
            <span className="text-sm font-medium text-gray-700">{user?.name}</span>
          </div>
        </header>

        <DisclaimerBanner />

        {/* Page content */}
        <main className="flex-1 overflow-y-auto">
          <motion.div
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3 }}
            className="p-4 lg:p-6 pb-24 lg:pb-6"
          >
            {children}
          </motion.div>
        </main>

        {/* Mobile bottom nav */}
        <nav className="lg:hidden fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 flex items-center justify-around px-2 py-2 z-30 shadow-lg">
          {mobileNavItems.map(({ to, icon: Icon, labelKey }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                classNames(
                  'flex flex-col items-center gap-0.5 px-3 py-1 rounded-xl transition-colors',
                  isActive ? 'text-teal-600' : 'text-gray-500 hover:text-teal-500'
                )
              }
            >
              {({ isActive }) => (
                <>
                  <Icon className={classNames('w-5 h-5', isActive ? 'text-teal-600' : 'text-gray-500')} />
                  <span className={classNames('text-xs font-medium', isActive ? 'text-teal-600' : 'text-gray-500')}>
                    {t(labelKey).split(' ')[0]}
                  </span>
                </>
              )}
            </NavLink>
          ))}
        </nav>
      </div>
    </div>
  )
}
