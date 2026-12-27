import { useEffect, useState, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import Sidebar from '../components/Sidebar'
import CaseCard from '../components/CaseCard'
import client from '../api/client'
import type { CaseOut, ApiResponse } from '../types'

const PRIORITIES = ['low', 'medium', 'high', 'critical'] as const

export default function Cases() {
  const navigate = useNavigate()
  const [cases, setCases] = useState<CaseOut[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(false)
  const [showForm, setShowForm] = useState(false)
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [priority, setPriority] = useState<typeof PRIORITIES[number]>('medium')
  const [creating, setCreating] = useState(false)
  const [createError, setCreateError] = useState('')

  const loadCases = useCallback(() => {
    setLoading(true)
    setError(false)
    client
      .get<ApiResponse<CaseOut[]>>('/cases')
      .then(res => {
        const sorted = [...res.data.data].sort(
          (a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime(),
        )
        setCases(sorted)
      })
      .catch(() => setError(true))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => { loadCases() }, [loadCases])

  function handleCreate(e: React.FormEvent) {
    e.preventDefault()
    if (!title.trim()) return
    setCreating(true)
    setCreateError('')
    client
      .post<ApiResponse<CaseOut>>('/cases', { title: title.trim(), description: description.trim() || null, priority })
      .then(res => {
        setCases(prev => [res.data.data, ...prev])
        setTitle('')
        setDescription('')
        setPriority('medium')
        setShowForm(false)
      })
      .catch(() => setCreateError('Failed to create case.'))
      .finally(() => setCreating(false))
  }

  return (
    <div className="ml-[220px] min-h-screen bg-cipher-navy">
      <Sidebar />
      <main className="p-8">
        <div className="flex items-center justify-between mb-8">
          <h1 className="text-2xl font-semibold text-cipher-primary">Investigations</h1>
          <button
            onClick={() => setShowForm(s => !s)}
            className="px-4 py-2 bg-cipher-amber text-cipher-navy text-sm font-bold rounded hover:bg-amber-400 transition-colors"
          >
            {showForm ? 'Cancel' : '+ New Case'}
          </button>
        </div>

        {showForm && (
          <form
            onSubmit={handleCreate}
            className="bg-cipher-surface border border-cipher-border rounded-lg p-6 mb-8 space-y-4"
          >
            <h2 className="text-cipher-secondary text-xs font-mono font-bold tracking-widest uppercase">
              Open New Investigation
            </h2>
            <div>
              <label className="block text-cipher-secondary text-xs mb-1">Title</label>
              <input
                value={title}
                onChange={e => setTitle(e.target.value)}
                placeholder="Operation name…"
                required
                className="w-full bg-cipher-navy border border-cipher-border rounded px-3 py-2 text-cipher-primary text-sm focus:outline-none focus:border-cipher-amber"
              />
            </div>
            <div>
              <label className="block text-cipher-secondary text-xs mb-1">Description</label>
              <textarea
                value={description}
                onChange={e => setDescription(e.target.value)}
                rows={2}
                className="w-full bg-cipher-navy border border-cipher-border rounded px-3 py-2 text-cipher-primary text-sm focus:outline-none focus:border-cipher-amber resize-none"
              />
            </div>
            <div>
              <label className="block text-cipher-secondary text-xs mb-1">Priority</label>
              <select
                value={priority}
                onChange={e => setPriority(e.target.value as typeof PRIORITIES[number])}
                className="bg-cipher-navy border border-cipher-border rounded px-3 py-2 text-cipher-primary text-sm focus:outline-none focus:border-cipher-amber"
              >
                {PRIORITIES.map(p => (
                  <option key={p} value={p}>{p.charAt(0).toUpperCase() + p.slice(1)}</option>
                ))}
              </select>
            </div>
            {createError && <p className="text-cipher-red text-xs">{createError}</p>}
            <button
              type="submit"
              disabled={creating}
              className="px-4 py-2 bg-cipher-amber text-cipher-navy text-sm font-bold rounded hover:bg-amber-400 transition-colors disabled:opacity-50"
            >
              {creating ? 'Creating…' : 'Create Case'}
            </button>
          </form>
        )}

        {loading && (
          <div className="space-y-3">
            {[1, 2, 3].map(i => (
              <div key={i} className="bg-cipher-surface border border-cipher-border rounded-lg p-4 animate-pulse">
                <div className="h-4 bg-cipher-border rounded w-1/3 mb-2" />
                <div className="h-3 bg-cipher-border rounded w-1/5" />
              </div>
            ))}
          </div>
        )}
        {error && (
          <div className="flex items-center gap-3 text-cipher-red text-sm">
            <span>Failed to load cases</span>
            <button onClick={loadCases} className="underline hover:no-underline">Retry</button>
          </div>
        )}
        {!loading && !error && cases.length === 0 && (
          <p className="text-cipher-secondary text-sm">No investigations yet. Create one above.</p>
        )}
        {!loading && !error && cases.length > 0 && (
          <div className="space-y-3">
            {cases.map(c => (
              <div key={c.id} onClick={() => navigate(`/cases/${c.id}`)} className="cursor-pointer">
                <CaseCard caseItem={c} />
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  )
}
