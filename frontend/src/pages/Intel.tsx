import { useState, useEffect, useCallback } from 'react'
import Sidebar from '../components/Sidebar'
import client from '../api/client'
import { colors } from '../theme/colors'
import type { CaseOut, EntityOut, OsintResultOut, ApiResponse } from '../types'

export default function Intel() {
  const [cases, setCases] = useState<CaseOut[]>([])
  const [selectedCaseId, setSelectedCaseId] = useState<string | null>(null)
  const [results, setResults] = useState<OsintResultOut[]>([])
  const [entityNames, setEntityNames] = useState<Record<string, string>>({})
  const [loading, setLoading] = useState(false)
  const [scanning, setScanning] = useState(false)
  const [scanProgress, setScanProgress] = useState({ done: 0, total: 0 })
  const [resultsError, setResultsError] = useState(false)

  useEffect(() => {
    client.get<ApiResponse<CaseOut[]>>('/cases').then(res => setCases(res.data.data))
  }, [])

  const loadResults = useCallback((caseId: string) => {
    setLoading(true)
    setResultsError(false)
    Promise.all([
      client.get<ApiResponse<OsintResultOut[]>>(`/osint/results?case_id=${caseId}`),
      client.get<ApiResponse<EntityOut[]>>(`/entities?case_id=${caseId}`),
    ])
      .then(([resultsRes, entitiesRes]) => {
        setResults(resultsRes.data.data)
        const nameMap: Record<string, string> = {}
        entitiesRes.data.data.forEach(e => { nameMap[e.id] = e.name })
        setEntityNames(nameMap)
      })
      .catch(() => {
        setResultsError(true)
        setResults([])
      })
      .finally(() => setLoading(false))
  }, [])

  function handleCaseChange(id: string) {
    setSelectedCaseId(id || null)
    setResults([])
    if (id) loadResults(id)
  }

  async function runOsintForAll() {
    if (!selectedCaseId) return
    setScanning(true)
    const entitiesRes = await client
      .get<ApiResponse<EntityOut[]>>(`/entities?case_id=${selectedCaseId}`)
      .catch(() => null)
    const entities = entitiesRes?.data.data ?? []
    setScanProgress({ done: 0, total: entities.length })
    for (let i = 0; i < entities.length; i++) {
      await client
        .post('/osint/search', { entity_id: entities[i].id, entity_name: entities[i].name })
        .catch(() => {})
      setScanProgress({ done: i + 1, total: entities.length })
    }
    setScanning(false)
    loadResults(selectedCaseId)
  }

  const grouped = results.reduce<Record<string, { name: string; items: OsintResultOut[] }>>((acc, r) => {
    if (!acc[r.entity_id]) {
      acc[r.entity_id] = { name: entityNames[r.entity_id] ?? r.entity_id.slice(0, 8), items: [] }
    }
    acc[r.entity_id].items.push(r)
    return acc
  }, {})

  const groupEntries = Object.values(grouped)

  return (
    <div className="flex h-screen" style={{ background: colors.navy }}>
      <Sidebar />
      <main className="ml-[220px] flex-1 flex flex-col overflow-hidden">
        {/* Header */}
        <div
          className="px-6 py-4 border-b flex items-center gap-4 flex-shrink-0"
          style={{ borderColor: colors.border }}
        >
          <h1
            className="font-mono font-bold tracking-widest text-sm"
            style={{ color: colors.amber }}
          >
            INTEL FEED
          </h1>
          <select
            value={selectedCaseId ?? ''}
            onChange={e => handleCaseChange(e.target.value)}
            className="rounded px-3 py-1.5 text-sm border outline-none"
            style={{
              background: colors.surface,
              borderColor: colors.border,
              color: colors.primary,
            }}
          >
            <option value="">— select case —</option>
            {cases.map(c => (
              <option key={c.id} value={c.id}>
                {c.title}
              </option>
            ))}
          </select>
          {selectedCaseId && (
            <button
              onClick={runOsintForAll}
              disabled={scanning}
              className="ml-auto text-xs font-mono px-3 py-1.5 rounded border transition-opacity disabled:opacity-50"
              style={{ color: colors.amber, borderColor: colors.amber }}
            >
              {scanning
                ? `Scanning ${scanProgress.done}/${scanProgress.total}...`
                : 'Run OSINT for all entities'}
            </button>
          )}
        </div>

        {/* Content */}
        <div className="flex-1 overflow-y-auto px-6 py-4">
          {!selectedCaseId && (
            <p className="text-sm font-mono mt-8 text-center" style={{ color: colors.muted }}>
              Select a case to view its intelligence feed
            </p>
          )}
          {selectedCaseId && loading && (
            <div className="space-y-3 mt-4">
              {[1, 2, 3, 4].map(i => (
                <div key={i} className="p-3 rounded border animate-pulse" style={{ borderColor: colors.border, background: colors.surface }}>
                  <div className="h-3 rounded w-1/5 mb-2" style={{ background: colors.border }} />
                  <div className="h-4 rounded w-2/3" style={{ background: colors.border }} />
                </div>
              ))}
            </div>
          )}
          {selectedCaseId && !loading && resultsError && (
            <div className="flex items-center gap-3 mt-8 text-sm font-mono justify-center" style={{ color: colors.red }}>
              <span>Failed to load intel</span>
              <button
                onClick={() => selectedCaseId && loadResults(selectedCaseId)}
                className="underline hover:no-underline"
              >
                Retry
              </button>
            </div>
          )}
          {selectedCaseId && !loading && !resultsError && results.length === 0 && (
            <p className="text-sm font-mono mt-8 text-center" style={{ color: colors.muted }}>
              No intelligence gathered yet. Run OSINT to populate the feed.
            </p>
          )}
          {!loading && !resultsError && groupEntries.length > 0 && (
            <div className="space-y-6">
              {groupEntries.map(group => (
                <div key={group.name}>
                  <p
                    className="text-xs font-mono tracking-widest mb-2 uppercase"
                    style={{ color: colors.muted }}
                  >
                    {group.name}
                  </p>
                  <div className="space-y-2">
                    {group.items.map(r => (
                      <div
                        key={r.id}
                        className="p-3 rounded border"
                        style={{ borderColor: colors.border, background: colors.surface }}
                      >
                        <div className="flex items-center gap-2 mb-1.5">
                          <span
                            className="text-xs px-1.5 py-0.5 rounded font-mono"
                            style={{
                              background:
                                r.source === 'wikipedia'
                                  ? `${colors.blue}22`
                                  : `${colors.amber}22`,
                              color:
                                r.source === 'wikipedia' ? colors.blue : colors.amber,
                            }}
                          >
                            {r.source === 'wikipedia' ? 'WIKI' : 'NEWS'}
                          </span>
                          <span className="text-xs font-mono" style={{ color: colors.muted }}>
                            {new Date(r.fetched_at).toLocaleDateString('en-GB')}
                          </span>
                        </div>
                        <a
                          href={r.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-sm font-medium leading-snug hover:underline block"
                          style={{ color: colors.primary }}
                        >
                          {r.title}
                        </a>
                        {r.summary && (
                          <p
                            className="text-xs mt-1 leading-relaxed line-clamp-3"
                            style={{ color: colors.secondary }}
                          >
                            {r.summary}
                          </p>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  )
}
