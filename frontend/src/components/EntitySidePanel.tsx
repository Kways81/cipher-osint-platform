import { useState } from 'react'
import { colors } from '../theme/colors'
import client from '../api/client'
import type { EntityOut, OsintResultOut, ApiResponse } from '../types'

interface Props {
  entity: EntityOut
  onClose: () => void
}

export default function EntitySidePanel({ entity, onClose }: Props) {
  const [osintOpen, setOsintOpen] = useState(false)
  const [osintResults, setOsintResults] = useState<OsintResultOut[] | null>(null)
  const [osintLoading, setOsintLoading] = useState(false)
  const [osintError, setOsintError] = useState(false)

  function handleOsintToggle() {
    const opening = !osintOpen
    setOsintOpen(opening)
    if (opening && osintResults === null) {
      setOsintLoading(true)
      setOsintError(false)
      client
        .post<ApiResponse<OsintResultOut[]>>('/osint/search', {
          entity_id: entity.id,
          entity_name: entity.name,
        })
        .then(res => setOsintResults(res.data.data))
        .catch(() => {
          setOsintError(true)
          setOsintResults([])
        })
        .finally(() => setOsintLoading(false))
    }
  }

  const metadataEntries = Object.entries(entity.metadata)

  return (
    <aside
      className="absolute top-0 right-0 h-full w-80 overflow-y-auto border-l z-20"
      style={{ background: colors.surface, borderColor: colors.border }}
    >
      {/* Header */}
      <div
        className="flex items-center justify-between px-4 py-3 border-b sticky top-0"
        style={{ background: colors.surface, borderColor: colors.border }}
      >
        <span className="font-mono text-sm font-semibold truncate pr-2" style={{ color: colors.primary }}>
          {entity.name}
        </span>
        <button
          onClick={onClose}
          className="text-xs flex-shrink-0 transition-colors hover:opacity-80"
          style={{ color: colors.secondary }}
        >
          ✕
        </button>
      </div>

      <div className="px-4 py-4 space-y-5">
        {/* Type badge */}
        <div className="flex items-center gap-3">
          <span
            className="text-xs px-2 py-0.5 rounded font-mono border uppercase tracking-wide"
            style={{ color: colors.secondary, borderColor: colors.border }}
          >
            {entity.type}
          </span>
        </div>

        {/* Risk bar */}
        <div>
          <div className="flex justify-between text-xs font-mono mb-1.5" style={{ color: colors.muted }}>
            <span>RISK SCORE</span>
            <span>{entity.risk_score.toFixed(2)}</span>
          </div>
          <div className="h-1.5 rounded-full" style={{ background: colors.border }}>
            <div
              className="h-1.5 rounded-full"
              style={{
                width: `${entity.risk_score * 100}%`,
                background:
                  entity.risk_score < 0.4
                    ? colors.green
                    : entity.risk_score < 0.7
                    ? colors.amber
                    : colors.red,
              }}
            />
          </div>
        </div>

        {/* Metadata */}
        {metadataEntries.length > 0 && (
          <div>
            <p className="text-xs font-mono mb-2 tracking-wider" style={{ color: colors.muted }}>
              METADATA
            </p>
            <div className="space-y-1">
              {metadataEntries.map(([k, v]) => (
                <div key={k} className="flex gap-2 text-xs font-mono">
                  <span style={{ color: colors.muted }}>{k}:</span>
                  <span style={{ color: colors.secondary }}>{String(v)}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* OSINT toggle section */}
        <div>
          <button
            onClick={handleOsintToggle}
            className="w-full flex items-center justify-between text-xs font-mono py-2 px-3 rounded border tracking-wider transition-opacity hover:opacity-80"
            style={{ color: colors.amber, borderColor: colors.border }}
          >
            <span>OSINT INTELLIGENCE</span>
            <span>{osintOpen ? '▲' : '▼'}</span>
          </button>

          {osintOpen && (
            <div className="mt-2 space-y-2">
              {osintLoading && (
                <p className="text-xs font-mono text-center py-4" style={{ color: colors.muted }}>
                  Searching...
                </p>
              )}
              {!osintLoading && osintError && (
                <p className="text-xs font-mono" style={{ color: colors.red }}>
                  Search failed.
                </p>
              )}
              {!osintLoading && osintResults !== null && osintResults.length === 0 && (
                <p className="text-xs font-mono" style={{ color: colors.muted }}>
                  No results found.
                </p>
              )}
              {!osintLoading &&
                osintResults !== null &&
                osintResults.map(r => (
                  <div key={r.id} className="p-2.5 rounded border" style={{ borderColor: colors.border }}>
                    <span
                      className="inline-block text-xs px-1.5 py-0.5 rounded font-mono mb-1.5"
                      style={{
                        background: r.source === 'wikipedia' ? `${colors.blue}22` : `${colors.amber}22`,
                        color: r.source === 'wikipedia' ? colors.blue : colors.amber,
                      }}
                    >
                      {r.source === 'wikipedia' ? 'WIKI' : 'NEWS'}
                    </span>
                    <a
                      href={r.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="block text-xs font-medium leading-snug hover:underline"
                      style={{ color: colors.primary }}
                    >
                      {r.title}
                    </a>
                    {r.summary && (
                      <p
                        className="text-xs mt-1 line-clamp-2 leading-relaxed"
                        style={{ color: colors.secondary }}
                      >
                        {r.summary}
                      </p>
                    )}
                  </div>
                ))}
            </div>
          )}
        </div>
      </div>
    </aside>
  )
}
