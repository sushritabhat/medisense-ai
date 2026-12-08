import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react'
import { authService } from '../services'

interface User {
  id: string
  name: string
  email: string
  language: string
  age?: number
  gender?: string
}

interface AuthContextType {
  user: User | null
  token: string | null
  loading: boolean
  login: (email: string, password: string) => Promise<void>
  register: (name: string, email: string, password: string, age?: number) => Promise<void>
  logout: () => void
  updateUser: (u: Partial<User>) => void
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [token, setToken] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const storedToken = localStorage.getItem('medisense_token')
    const storedUser = localStorage.getItem('medisense_user')
    if (storedToken && storedUser) {
      setToken(storedToken)
      setUser(JSON.parse(storedUser))
    }
    setLoading(false)
  }, [])

  const login = async (email: string, password: string) => {
    const res = await authService.login({ email, password })
    const { access_token, user: u } = res.data
    localStorage.setItem('medisense_token', access_token)
    localStorage.setItem('medisense_user', JSON.stringify(u))
    setToken(access_token)
    setUser(u)
  }

  const register = async (name: string, email: string, password: string, age?: number) => {
    const res = await authService.register({ name, email, password, age })
    const { access_token, user: u } = res.data
    localStorage.setItem('medisense_token', access_token)
    localStorage.setItem('medisense_user', JSON.stringify(u))
    setToken(access_token)
    setUser(u)
  }

  const logout = () => {
    localStorage.removeItem('medisense_token')
    localStorage.removeItem('medisense_user')
    setToken(null)
    setUser(null)
  }

  const updateUser = (updates: Partial<User>) => {
    if (!user) return
    const updated = { ...user, ...updates }
    setUser(updated)
    localStorage.setItem('medisense_user', JSON.stringify(updated))
  }

  return (
    <AuthContext.Provider value={{ user, token, loading, login, register, logout, updateUser }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within AuthProvider')
  return ctx
}
