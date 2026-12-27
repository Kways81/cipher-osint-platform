import React, { createContext, useContext, useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import client from '../api/client'
import type { UserOut, ApiResponse } from '../types'

interface AuthContextValue {
  user: UserOut | null
  token: string | null
  isLoading: boolean
  login: (username: string, password: string) => Promise<void>
  logout: () => void
}

const AuthContext = createContext<AuthContextValue | null>(null)

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<UserOut | null>(null)
  const [token, setToken] = useState<string | null>(localStorage.getItem('cipher_token'))
  const [isLoading, setIsLoading] = useState(true)
  const navigate = useNavigate()

  useEffect(() => {
    const stored = localStorage.getItem('cipher_token')
    if (!stored) {
      setIsLoading(false)
      return
    }
    client
      .get<ApiResponse<UserOut>>('/auth/me')
      .then(res => setUser(res.data.data))
      .catch(() => {
        localStorage.removeItem('cipher_token')
        setToken(null)
      })
      .finally(() => setIsLoading(false))
  }, [])

  async function login(username: string, password: string): Promise<void> {
    const res = await client.post<ApiResponse<{ access_token: string; token_type: string }>>(
      '/auth/login',
      { username, password },
    )
    const accessToken = res.data.data.access_token
    localStorage.setItem('cipher_token', accessToken)
    setToken(accessToken)
    const meRes = await client.get<ApiResponse<UserOut>>('/auth/me')
    setUser(meRes.data.data)
    navigate('/')
  }

  function logout(): void {
    localStorage.removeItem('cipher_token')
    setToken(null)
    setUser(null)
    navigate('/login')
  }

  return (
    <AuthContext.Provider value={{ user, token, isLoading, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider')
  return ctx
}
