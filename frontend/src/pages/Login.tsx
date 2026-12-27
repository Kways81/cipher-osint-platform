import { useState, type FormEvent } from 'react'
import { Navigate } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'

export default function Login() {
  const { login, token } = useAuth()
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)

  if (token) return <Navigate to="/" replace />

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setError('')
    setIsSubmitting(true)
    try {
      await login(username, password)
    } catch (err: unknown) {
      const detail =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(detail ?? 'Login failed. Please try again.')
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <div className="min-h-screen bg-cipher-navy flex items-center justify-center">
      <div className="bg-cipher-surface border border-cipher-border rounded-lg p-8 w-full max-w-sm">
        <h1 className="text-cipher-amber font-mono text-3xl font-bold tracking-widest text-center mb-1">
          CIPHER
        </h1>
        <p className="text-cipher-secondary text-sm text-center mb-8">Intelligence Platform</p>
        <form onSubmit={handleSubmit} className="space-y-4">
          <input
            type="text"
            placeholder="Username"
            value={username}
            onChange={e => setUsername(e.target.value)}
            required
            autoComplete="username"
            className="w-full bg-cipher-navy border border-cipher-border text-cipher-primary placeholder-cipher-muted rounded px-3 py-2 focus:outline-none focus:border-cipher-amber"
          />
          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={e => setPassword(e.target.value)}
            required
            autoComplete="current-password"
            className="w-full bg-cipher-navy border border-cipher-border text-cipher-primary placeholder-cipher-muted rounded px-3 py-2 focus:outline-none focus:border-cipher-amber"
          />
          <button
            type="submit"
            disabled={isSubmitting}
            className="w-full bg-cipher-amber text-cipher-navy font-mono font-bold py-2 rounded tracking-widest hover:opacity-90 disabled:opacity-50 transition-opacity"
          >
            {isSubmitting ? 'SIGNING IN…' : 'SIGN IN'}
          </button>
          {error && (
            <p className="text-cipher-red text-sm text-center">{error}</p>
          )}
        </form>
      </div>
    </div>
  )
}
