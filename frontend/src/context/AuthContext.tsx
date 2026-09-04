import { createContext, useContext, useState, type ReactNode } from 'react'
import * as api from '../lib/api'

interface AuthContextValue {
  isAuthenticated: boolean
  login: (email: string, password: string) => Promise<void>
  register: (email: string, password: string, fullName?: string) => Promise<void>
  logout: () => void
}

const AuthContext = createContext<AuthContextValue | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [isAuthenticated, setIsAuthenticated] = useState(api.isLoggedIn())

  async function login(email: string, password: string) {
    await api.login(email, password)
    setIsAuthenticated(true)
  }

  async function register(email: string, password: string, fullName?: string) {
    await api.register(email, password, fullName)
    await login(email, password)
  }

  function logout() {
    api.clearToken()
    setIsAuthenticated(false)
  }

  return (
    <AuthContext.Provider value={{ isAuthenticated, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within AuthProvider')
  return ctx
}