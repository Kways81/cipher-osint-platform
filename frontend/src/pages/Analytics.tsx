import { useEffect, useState, useCallback } from 'react'
import Sidebar from '../components/Sidebar'
import client from '../api/client'
import type {
  ApiResponse,
  CaseOut,
  EntityOut,
  AnalyticsRunOut,
  GlobalAnalyticsData,
  AnalyticsResultsData,
  EntityAnalytics,
} from '../types'
import { colors } from '../theme/colors'

function riskColor(score: number): string {
  if (score >= 0.7) return colors.red
  if (score >= 0.4) return colors.amber
  return colors.green
}

function riskLabel(score: number): string {
  if (score >= 0.7) return 'HIGH'
  if (score >= 0.4) return 'MED'
  return 'LOW'
}

function getAnalytics(entity: EntityOut): EntityAnalytics | null {
  const meta = entity.metadata as Record<string, unknown>
  return (meta?.analytics as EntityAnalytics) ?? null
}

function StatCard({
  label,
  value,
  loading,
  color,
}: {
  label: string
  value: string
  loading: boolean
  color: string
}) {
  return (
    <div className="bg-cipher-surface border border-cipher-border rounded-lg p-5">
      <div className="text-cipher-secondary text-xs font-mono uppercase tracking-widest mb-2">{label}</div>
      {loading ? (
        <div className="w-4 h-4 border-2 border-cipher-amber border-t-transparent rounded-full animate-spin" />
      ) : (
        <div className="text-2xl font-bold font-mono" style={{ color }}>
          {value}
        </div>
      )}
    </div>
  )
}

export default function Analytics() {
  const [cases, setCases] = useState<CaseOut[]>([])
  const [selectedCaseId, setSelectedCaseId] = useState<string>('')
  const [globalData, setGlobalData] = useState<GlobalAnalyticsData | null>(null)
  const [resultsData, setResultsData] = useState<AnalyticsResultsData | null>(null)
  const [running, setRunning] = useState(false)
  const [runError, setRunError] = useState('')
  const [loadingResults, setLoadingResults] = useState(false)
  const [loadingGlobal, setLoadingGlobal] = useState(true)
  const [globalError, setGlobalError] = useState(false)
  const [resultsError, setResultsError] = useState(false)

  useEffect(() => {
    client.get<ApiResponse<CaseOut[]>>('/cases').then(res => {
      const sorted = [...res.data.data].sort(
        (a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime(),
      )
      setCases(sorted)
      if (sorted.length > 0) setSelectedCaseId(sorted[0].id)
    })
  }, [])

  const loadGlobal = useCallback(() => {
    setLoadingGlobal(true)
    setGlobalError(false)
    client
      .get<ApiResponse<GlobalAnalyticsData>>('/analytics/global')
      .then(res => setGlobalData(res.data.data))
      .catch(() => setGlobalError(true))
      .finally(() => setLoadingGlobal(false))
  }, [])

  useEffect(() => {
    loadGlobal()
  }, [loadGlobal])

  const loadResults = useCallback((caseId: string) => {
    if (!caseId) return
    setLoadingResults(true)
    setResultsData(null)
    setResultsError(false)
    client
      .get<ApiResponse<AnalyticsResultsData>>(`/analytics/results?case_id=${caseId}`)
      .then(res => setResultsData(res.data.data))
      .catch(() => setResultsError(true))
      .finally(() => setLoadingResults(false))
  }, [])

  useEffect(() => {
    if (selectedCaseId) loadResults(selectedCaseId)
  }, [selectedCaseId, loadResults])

  function handleRun() {
    if (!selectedCaseId || running) return
    setRunning(true)
    setRunError('')
    client
      .post<ApiResponse<AnalyticsRunOut>>(`/analytics/run?case_id=${selectedCaseId}`)
      .then(() => {
        loadResults(selectedCaseId)
        loadGlobal()
      })
      .catch(err => {
        const detail = err?.response?.data?.detail ?? 'Analysis failed'
        setRunError(typeof detail === 'string' ? detail : 'Analysis failed')
      })
      .finally(() => setRunning(false))
  }

  const sortedEntities = [...(resultsData?.entities ?? [])].sort(
    (a, b) => b.risk_score - a.risk_score,
  )

  const run = resultsData?.run ?? null

  return (
    <div className="ml-[220px] min-h-screen bg-cipher-navy">
      <Sidebar />
      <main className="p-8 space-y-8">
        <h1 className="text-2xl font-semibold text-cipher-primary">Analytics</h1>

        {/* Global stats */}
        <div className="grid grid-cols-3 gap-4">
          <StatCard
            label="Avg Risk Score"
            value={globalData ? globalData.average_risk_score.toFixed(3) : '—'}
            loading={loadingGlobal}
            color={
              globalData
                ? riskColor(globalData.average_risk_score)
                : colors.secondary
            }
          />
          <StatCard
            label="Total Anomalies"
            value={globalData ? String(globalData.total_anomalies) : '—'}
            loading={loadingGlobal}
            color={colors.amber}
          />
          <StatCard
            label="Top Entities Tracked"
            value={globalData ? String(globalData.top_entities.length) : '—'}
            loading={loadingGlobal}
            color={colors.blue}
          />
        </div>

        {globalError && (
          <div className="flex items-center gap-3 text-cipher-red text-sm">
            <span>Failed to load global stats</span>
            <button onClick={loadGlobal} className="underline hover:no-underline">Retry</button>
          </div>
        )}

        {/* Case selector + run */}
        <div className="bg-cipher-surface border border-cipher-border rounded-lg p-6">
          <h2 className="text-cipher-secondary text-xs font-mono font-bold tracking-widest uppercase mb-4">
            Run Case Analysis
          </h2>
          <div className="flex items-end gap-4 flex-wrap">
            <div className="flex-1 min-w-[200px]">
              <label className="block text-cipher-secondary text-xs mb-1">Case</label>
              <select
                value={selectedCaseId}
                onChange={e => setSelectedCaseId(e.target.value)}
                className="w-full bg-cipher-navy border border-cipher-border rounded px-3 py-2 text-cipher-primary text-sm focus:outline-none focus:border-cipher-amber"
              >
                {cases.map(c => (
                  <option key={c.id} value={c.id}>
                    {c.title}
                  </option>
                ))}
              </select>
            </div>
            <button
              onClick={handleRun}
              disabled={running || !selectedCaseId}
              className="px-5 py-2 bg-cipher-amber text-cipher-navy text-sm font-bold rounded hover:bg-amber-400 transition-colors disabled:opacity-50 flex items-center gap-2"
            >
              {running && (
                <span className="w-3 h-3 border-2 border-cipher-navy border-t-transparent rounded-full animate-spin inline-block" />
              )}
              {running ? 'Running…' : 'Run Analysis'}
            </button>
          </div>
          {runError && <p className="text-cipher-red text-xs mt-3">{runError}</p>}
          {run && (
            <div className="mt-3 text-xs text-cipher-secondary font-mono">
              Last run:{' '}
              {run.ran_at ? new Date(run.ran_at).toLocaleString() : 'N/A'}
              {' · '}
              <span
                style={{
                  color:
                    run.status === 'complete'
                      ? colors.green
                      : run.status === 'failed'
                        ? colors.red
                        : colors.amber,
                }}
              >
                {run.status.toUpperCase()}
              </span>
              {run.error && (
                <span className="text-cipher-red ml-2">{run.error}</span>
              )}
            </div>
          )}
        </div>

        {/* Entity risk table */}
        {loadingResults && (
          <div className="space-y-2">
            {[1, 2, 3].map(i => (
              <div key={i} className="bg-cipher-surface border border-cipher-border rounded-lg p-4 animate-pulse">
                <div className="h-4 bg-cipher-border rounded w-1/4 mb-2" />
                <div className="h-3 bg-cipher-border rounded w-1/2" />
              </div>
            ))}
          </div>
        )}
        {!loadingResults && resultsError && (
          <div className="flex items-center gap-3 text-cipher-red text-sm">
            <span>Failed to load results</span>
            <button onClick={() => selectedCaseId && loadResults(selectedCaseId)} className="underline hover:no-underline">Retry</button>
          </div>
        )}
        {!loadingResults && !resultsError && sortedEntities.length > 0 ? (
          <div className="bg-cipher-surface border border-cipher-border rounded-lg overflow-hidden">
            <div className="px-6 py-4 border-b border-cipher-border">
              <h2 className="text-xs font-mono font-bold tracking-widest text-cipher-secondary uppercase">
                Entity Risk Scores
              </h2>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-cipher-border text-cipher-secondary text-xs font-mono uppercase tracking-widest">
                    <th className="text-left px-6 py-3">Entity</th>
                    <th className="text-left px-6 py-3">Type</th>
                    <th className="text-left px-6 py-3">Risk</th>
                    <th className="text-left px-6 py-3">Score</th>
                    <th className="text-left px-6 py-3">Degree</th>
                    <th className="text-left px-6 py-3">Betweenness</th>
                    <th className="text-left px-6 py-3">Community</th>
                  </tr>
                </thead>
                <tbody>
                  {sortedEntities.map(e => {
                    const net = getAnalytics(e)
                    const color = riskColor(e.risk_score)
                    return (
                      <tr
                        key={e.id}
                        className="border-b border-cipher-border last:border-0 hover:bg-cipher-navy transition-colors"
                      >
                        <td className="px-6 py-3 text-cipher-primary font-medium">{e.name}</td>
                        <td className="px-6 py-3 text-cipher-secondary font-mono text-xs">{e.type}</td>
                        <td className="px-6 py-3">
                          <span className="text-xs font-bold font-mono" style={{ color }}>
                            {riskLabel(e.risk_score)}
                          </span>
                        </td>
                        <td className="px-6 py-3">
                          <div className="flex items-center gap-2">
                            <div className="w-24 h-1.5 bg-cipher-border rounded-full overflow-hidden">
                              <div
                                className="h-full rounded-full"
                                style={{
                                  width: `${Math.round(e.risk_score * 100)}%`,
                                  backgroundColor: color,
                                }}
                              />
                            </div>
                            <span className="text-cipher-secondary text-xs font-mono">
                              {e.risk_score.toFixed(3)}
                            </span>
                          </div>
                        </td>
                        <td className="px-6 py-3 text-cipher-secondary text-xs font-mono">
                          {net ? net.degree : '—'}
                        </td>
                        <td className="px-6 py-3 text-cipher-secondary text-xs font-mono">
                          {net ? net.betweenness.toFixed(4) : '—'}
                        </td>
                        <td className="px-6 py-3 text-cipher-secondary text-xs font-mono">
                          {net ? net.community : '—'}
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          </div>
        ) : selectedCaseId && !loadingResults ? (
          <p className="text-cipher-secondary text-sm">
            No results yet. Run analysis to populate risk scores.
          </p>
        ) : null}

        {/* Top global risk entities */}
        {globalData && globalData.top_entities.length > 0 && (
          <div className="bg-cipher-surface border border-cipher-border rounded-lg overflow-hidden">
            <div className="px-6 py-4 border-b border-cipher-border">
              <h2 className="text-xs font-mono font-bold tracking-widest text-cipher-secondary uppercase">
                Top Risk Entities — Global
              </h2>
            </div>
            <div className="divide-y divide-cipher-border">
              {globalData.top_entities.map((te, i) => (
                <div
                  key={te.id}
                  className="flex items-center gap-4 px-6 py-3 hover:bg-cipher-navy transition-colors"
                >
                  <span className="text-cipher-muted text-xs font-mono w-5">{i + 1}</span>
                  <div className="flex-1">
                    <div className="text-cipher-primary text-sm font-medium">{te.name}</div>
                    <div className="text-cipher-secondary text-xs font-mono">
                      {te.type} · {te.case_title}
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <div className="w-20 h-1.5 bg-cipher-border rounded-full overflow-hidden">
                      <div
                        className="h-full rounded-full"
                        style={{
                          width: `${Math.round(te.risk_score * 100)}%`,
                          backgroundColor: riskColor(te.risk_score),
                        }}
                      />
                    </div>
                    <span
                      className="text-xs font-mono font-bold w-10 text-right"
                      style={{ color: riskColor(te.risk_score) }}
                    >
                      {te.risk_score.toFixed(3)}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>
    </div>
  )
}
