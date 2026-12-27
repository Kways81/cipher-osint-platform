import { useEffect, useState, useCallback } from 'react'
import Sidebar from '../components/Sidebar'
import CaseCard from '../components/CaseCard'
import { useAuth } from '../hooks/useAuth'
import client from '../api/client'
import type { StatsOut, CaseOut, ApiResponse } from '../types'

export default function Dashboard() {
  const { user } = useAuth()
  const [stats, setStats] = useState<StatsOut | null>(null)
  const [cases, setCases] = useState<CaseOut[]>([])
  const [statsLoading, setStatsLoading] = useState(true)
  const [casesLoading, setCasesLoading] = useState(true)
  const [statsError, setStatsError] = useState(false)
  const [casesError, setCasesError] = useState(false)

  const loadStats = useCallback(() => {
    setStatsLoading(true)
    setStatsError(false)
    client
      .get<ApiResponse<StatsOut>>('/stats')
      .then(res => setStats(res.data.data))
      .catch(() => setStatsError(true))
      .finally(() => setStatsLoading(false))
  }, [])

  const loadCases = useCallback(() => {
    setCasesLoading(true)
    setCasesError(false)
    client
      .get<ApiResponse<CaseOut[]>>('/cases')
      .then(res => {
        const sorted = [...res.data.data].sort(
          (a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime(),
        )
        setCases(sorted.slice(0, 5))
      })
      .catch(() => setCasesError(true))
      .finally(() => setCasesLoading(false))
  }, [])

  useEffect(() => {
    loadStats()
    loadCases()
  }, [loadStats, loadCases])

  const today = new Date().toLocaleDateString('en-GB', {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  })

  const statCards = [
    { label: 'OPEN', sub: 'cases', value: stats?.open_cases },
    { label: 'CLOSED', sub: 'cases', value: stats?.closed_cases },
    { label: 'ARCHIVED', sub: 'cases', value: stats?.archived_cases },
    { label: 'ENTITIES', sub: 'tracked', value: stats?.total_entities },
  ]

  return (
    <div className="ml-[220px] min-h-screen bg-cipher-navy">
      <Sidebar />

      <main className="p-8">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <h1 className="text-2xl font-semibold text-cipher-primary">
            Good morning,{' '}
            <span className="text-cipher-amber">{user?.username}</span>
          </h1>
          <span className="text-cipher-secondary text-sm font-mono">{today}</span>
        </div>

        {/* Stat Cards */}
        <div className="grid grid-cols-4 gap-4 mb-8">
          {statCards.map(({ label, sub, value }) => (
            <div
              key={label}
              className="bg-cipher-surface border border-cipher-border rounded-lg p-5"
            >
              {statsLoading ? (
                <div className="h-9 bg-cipher-border rounded animate-pulse mb-2" />
              ) : statsError ? (
                <span className="text-cipher-red text-3xl font-mono font-bold">—</span>
              ) : (
                <span className="text-3xl font-mono font-bold text-cipher-primary">
                  {value ?? 0}
                </span>
              )}
              <p className="text-cipher-amber text-xs font-mono font-bold tracking-widest mt-1">
                {label}
              </p>
              <p className="text-cipher-secondary text-xs">{sub}</p>
            </div>
          ))}
        </div>

        {statsError && (
          <div className="mb-6 flex items-center gap-3 text-cipher-red text-sm">
            <span>Failed to load stats</span>
            <button onClick={loadStats} className="underline hover:no-underline">
              Retry
            </button>
          </div>
        )}

        {/* Recent Cases */}
        <div>
          <h2 className="text-cipher-secondary text-xs font-mono font-bold tracking-widest uppercase mb-4">
            Recent Cases
          </h2>

          {casesLoading && (
            <div className="space-y-3">
              {[1, 2, 3].map(i => (
                <div key={i} className="bg-cipher-surface border border-cipher-border rounded-lg p-4 animate-pulse">
                  <div className="h-4 bg-cipher-border rounded w-1/3 mb-2" />
                  <div className="h-3 bg-cipher-border rounded w-1/5" />
                </div>
              ))}
            </div>
          )}

          {casesError && (
            <div className="flex items-center gap-3 text-cipher-red text-sm">
              <span>Failed to load cases</span>
              <button onClick={loadCases} className="underline hover:no-underline">
                Retry
              </button>
            </div>
          )}

          {!casesLoading && !casesError && cases.length === 0 && (
            <p className="text-cipher-secondary text-sm">No cases yet.</p>
          )}

          {!casesLoading && !casesError && cases.length > 0 && (
            <div className="space-y-3">
              {cases.map(c => (
                <CaseCard key={c.id} caseItem={c} />
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  )
}
