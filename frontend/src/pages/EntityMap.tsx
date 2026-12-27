import { useState, useEffect } from 'react'
import { useSearchParams } from 'react-router-dom'
import Sidebar from '../components/Sidebar'
import GraphCanvas from '../components/GraphCanvas'
import EntitySidePanel from '../components/EntitySidePanel'
import { useEntities } from '../hooks/useEntities'
import client from '../api/client'
import { colors } from '../theme/colors'
import type { CaseOut, EntityOut, ApiResponse } from '../types'

export default function EntityMap() {
  const [searchParams, setSearchParams] = useSearchParams()
  const [cases, setCases] = useState<CaseOut[]>([])
  const [selectedCaseId, setSelectedCaseId] = useState<string | null>(
    searchParams.get('case'),
  )
  const [selectedEntity, setSelectedEntity] = useState<EntityOut | null>(null)

  const { entities, relationships, loading, error, reload } = useEntities(selectedCaseId)

  useEffect(() => {
    client
      .get<ApiResponse<CaseOut[]>>('/cases')
      .then(res => setCases(res.data.data))
  }, [])

  function handleCaseChange(id: string) {
    setSelectedCaseId(id || null)
    setSearchParams(id ? { case: id } : {})
    setSelectedEntity(null)
  }

  return (
    <div className="ml-[220px] min-h-screen bg-cipher-navy">
      <Sidebar />
      <main className="flex flex-col overflow-hidden h-screen">
        {/* Header */}
        <div
          className="px-6 py-4 border-b flex items-center gap-4 flex-shrink-0"
          style={{ borderColor: colors.border }}
        >
          <h1
            className="font-mono font-bold tracking-widest text-sm"
            style={{ color: colors.amber }}
          >
            ENTITY MAP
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
          {selectedCaseId && !loading && (
            <span className="text-xs font-mono" style={{ color: colors.muted }}>
              {entities.length} entities · {relationships.length} relationships
            </span>
          )}
        </div>

        {/* Graph area */}
        <div className="flex-1 relative overflow-hidden">
          {!selectedCaseId && (
            <div
              className="absolute inset-0 flex items-center justify-center text-sm font-mono"
              style={{ color: colors.muted }}
            >
              Select a case to view its entity network
            </div>
          )}
          {selectedCaseId && loading && (
            <div
              className="absolute inset-0 flex items-center justify-center text-sm font-mono"
              style={{ color: colors.secondary }}
            >
              Loading...
            </div>
          )}
          {selectedCaseId && !loading && error && (
            <div
              className="absolute inset-0 flex items-center justify-center gap-3 text-sm font-mono"
              style={{ color: colors.red }}
            >
              <span>Failed to load entity map</span>
              <button
                onClick={reload}
                className="underline hover:no-underline"
                style={{ color: colors.secondary }}
              >
                Retry
              </button>
            </div>
          )}
          {selectedCaseId && !loading && !error && entities.length === 0 && (
            <div
              className="absolute inset-0 flex items-center justify-center text-sm font-mono"
              style={{ color: colors.muted }}
            >
              No entities in this case
            </div>
          )}
          {selectedCaseId && !loading && !error && entities.length > 0 && (
            <GraphCanvas
              entities={entities}
              relationships={relationships}
              onNodeSelect={setSelectedEntity}
              selectedEntityId={selectedEntity?.id ?? null}
            />
          )}

          {selectedEntity && (
            <EntitySidePanel
              entity={selectedEntity}
              onClose={() => setSelectedEntity(null)}
            />
          )}
        </div>
      </main>
    </div>
  )
}
