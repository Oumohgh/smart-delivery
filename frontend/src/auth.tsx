import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { ApiError, api, json, tokenStore, type User } from './api'

type AuthState = {
  user: User | null; loading: boolean; failure: string; expired: boolean;
  login(email: string, password: string): Promise<void>;
  logout(): void; retry(): void;
}

const AuthContext = createContext<AuthState | null>(null)

function expiration(token: string) {
  try {
    const claim = token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')
    return Number(JSON.parse(atob(claim)).exp) * 1000
  } catch { return 0 }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const queryClient = useQueryClient()
  const [user, setUser] = useState<User | null>(null)
  const [token, setToken] = useState(tokenStore.read)
  const [loading, setLoading] = useState(Boolean(token))
  const [expired, setExpired] = useState(false)
  const [failure, setFailure] = useState('')
  const [attempt, setAttempt] = useState(0)

  const close = useCallback((sessionExpired = false) => {
    tokenStore.clear()
    queryClient.clear()
    setToken(null)
    setUser(null)
    setLoading(false)
    setFailure('')
    setExpired(sessionExpired)
  }, [queryClient])

  useEffect(() => {
    const handle = () => close(true)
    window.addEventListener('smartlogi-session-ended', handle)
    return () => window.removeEventListener('smartlogi-session-ended', handle)
  }, [close])

  useEffect(() => {
    if (!token) return
    let active = true
    const remaining = expiration(token) - Date.now()
    if (!Number.isFinite(remaining) || remaining <= 0) {
      close(true)
      return
    }
    const timer = window.setTimeout(() => close(true), remaining)
    api<User>('/api/auth/me').then((profile) => {
      if (active) { setUser(profile); setFailure(''); setLoading(false) }
    }).catch((error: unknown) => {
      if (!active) return
      if (error instanceof ApiError && error.status === 401) close(true)
      else {
        setFailure('La session ne peut pas être vérifiée. Réessayez dans un instant.')
        setLoading(false)
      }
    })
    return () => { active = false; window.clearTimeout(timer) }
  }, [token, attempt, close])

  const login = async (email: string, password: string) => {
    const data = await api<{ access_token: string }>('/api/auth/login', json('POST', { email, password }), true)
    queryClient.clear()
    tokenStore.write(data.access_token)
    setExpired(false)
    setFailure('')
    setLoading(true)
    setToken(data.access_token)
  }
  return <AuthContext.Provider value={{ user, loading, expired, failure, login, logout: () => close(), retry: () => {
    setLoading(true)
    setFailure('')
    setAttempt((value) => value + 1)
  } }}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) throw new Error('AuthProvider absent.')
  return context
}
