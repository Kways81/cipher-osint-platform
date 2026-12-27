import { useEffect, useState, useCallback } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import Sidebar from '../components/Sidebar'
import { useEntities } from '../hooks/useEntities'
import client from '../api/client'
import type { CaseOut, EntityOut, OsintResultOut, ApiResponse, NoteOut } from '../types'

const ENTITY_TYPES = ['person', 'organisation', 'location', 'vehicle', 'asset', 'event'] as const

export default function CaseDetail() {
  const { caseId } = useParams<{ caseId: string }>()
  const navigate = useNavigate()
  const [caseData, setCaseData] = useState<CaseOut | null>(null)
  const [caseLoading, setCaseLoading] = useState(true)
  const { entities, loading: entitiesLoading, reload } = useEntities(caseId ?? null)
  const [selected, setSelected] = useState<EntityOut | null>(null)
  const [osintResults, setOsintResults] = useState<OsintResultOut[]>([])
  const [osintLoading, setOsintLoading] = useState(false)
  const [searching, setSearching] = useState(false)
  const [showAddEntity, setShowAddEntity] = useState(false)
  const [newName, setNewName] = useState('')
  const [newType, setNewType] = useState<typeof ENTITY_TYPES[number]>('person')
  const [adding, setAdding] = useState(false)
  const [notes, setNotes] = useState<NoteOut[]>([])
  const [notesLoading, setNotesLoading] = useState(false)
  const [notesError, setNotesError] = useState(false)
  const [noteBody, setNoteBody] = useState('')
  const [submittingNote, setSubmittingNote] = useState(false)
  const [noteSubmitError, setNoteSubmitError] = useState('')

  const loadNotes = useCallback(() => {
    if (!caseId) return
    setNotesLoading(true)
    setNotesError(false)
    client
      .get<ApiResponse<NoteOut[]>>(`/notes?case_id=${caseId}`)
      .then(res => setNotes(res.data.data))
      .catch(() => setNotesError(true))
      .finally(() => setNotesLoading(false))
  }, [caseId])

  useEffect(() => {
    if (!caseId) return
    setCaseLoading(true)
    client
      .get<ApiResponse<CaseOut>>(`/cases/${caseId}`)
      .then(res => setCaseData(res.data.data))
      .finally(() => setCaseLoading(false))
    loadNotes()
  }, [caseId, loadNotes])

  const selectEntity = useCallback((entity: EntityOut) => {
    setSelected(entity)
    setOsintLoading(true)
    client
      .get<ApiResponse<OsintResultOut[]>>(`/osint/results?case_id=${caseId}`)
      .then(res => {
        const forEntity = res.data.data.filter(r => r.entity_id === entity.id)
        setOsintResults(forEntity)
      })
      .finally(() => setOsintLoading(false))
  }, [caseId])

  const runOsint = useCallback(() => {
    if (!selected) return
    setSearching(true)
    client
      .post<ApiResponse<OsintResultOut[]>>('/osint/search', {
        entity_id: selected.id,
        entity_name: selected.name,
      })
      .then(res => setOsintResults(res.data.data))
      .finally(() => setSearching(false))
  }, [selected])

  function submitNote(e: React.FormEvent) {
    e.preventDefault()
    if (!noteBody.trim() || !caseId) return
    setSubmittingNote(true)
    setNoteSubmitError('')
    client
      .post('/notes', { case_id: caseId, body: noteBody.trim() })
      .then(() => {
        setNoteBody('')
        loadNotes()
      })
      .catch(() => setNoteSubmitError('Failed to save note. Try again.'))
      .finally(() => setSubmittingNote(false))
  }

  function addEntity(e: React.FormEvent) {
    e.preventDefault()
    if (!newName.trim() || !caseId) return
    setAdding(true)
    client
      .post('/entities', { case_id: caseId, name: newName.trim(), type: newType })
      .then(() => {
        setNewName('')
        setNewType('person')
        setShowAddEntity(false)
        reload()
      })
      .finally(() => setAdding(false))
  }

  const statusColour: Record<string, string> = {
    open: 'text-cipher-green',
    closed: 'text-cipher-secondary',
    archived: 'text-cipher-muted',
  }

  return (
    <div className="ml-[220px] min-h-screen bg-cipher-navy">
      <Sidebar />
      <main className="p-8">
        <button
          onClick={() => navigate('/cases')}
          className="text-cipher-secondary text-xs hover:text-cipher-primary mb-4 inline-flex items-center gap-1"
        >
          ← Cases
        </button>

        {caseLoading && (
          <div className="flex items-center gap-2 text-cipher-secondary text-sm mb-8">
            <div className="w-4 h-4 border-2 border-cipher-amber border-t-transparent rounded-full animate-spin" />
            <span>Loading…</span>
          </div>
        )}

        {caseData && (
          <div className="mb-8">
            <h1 className="text-2xl font-semibold text-cipher-primary">{caseData.title}</h1>
            <div className="flex items-center gap-4 mt-2">
              <span className={`text-xs font-mono font-bold uppercase ${statusColour[caseData.status] ?? 'text-cipher-secondary'}`}>
                {caseData.status}
              </span>
              <span className="text-cipher-secondary text-xs">{caseData.priority} priority</span>
              {caseData.description && (
                <span className="text-cipher-secondary text-xs">{caseData.description}</span>
              )}
            </div>
          </div>
        )}

        <div className="grid grid-cols-2 gap-6">
          {/* Entity list */}
          <div className="bg-cipher-surface border border-cipher-border rounded-lg p-5">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-cipher-secondary text-xs font-mono font-bold tracking-widest uppercase">
                Entities ({entities.length})
              </h2>
              <button
                onClick={() => setShowAddEntity(s => !s)}
                className="text-cipher-amber text-xs hover:underline"
              >
                {showAddEntity ? 'Cancel' : '+ Add'}
              </button>
            </div>

            {showAddEntity && (
              <form onSubmit={addEntity} className="mb-4 space-y-2">
                <input
                  value={newName}
                  onChange={e => setNewName(e.target.value)}
                  placeholder="Entity name…"
                  required
                  className="w-full bg-cipher-navy border border-cipher-border rounded px-3 py-1.5 text-cipher-primary text-sm focus:outline-none focus:border-cipher-amber"
                />
                <select
                  value={newType}
                  onChange={e => setNewType(e.target.value as typeof ENTITY_TYPES[number])}
                  className="w-full bg-cipher-navy border border-cipher-border rounded px-3 py-1.5 text-cipher-primary text-sm focus:outline-none focus:border-cipher-amber"
                >
                  {ENTITY_TYPES.map(t => (
                    <option key={t} value={t}>{t.charAt(0).toUpperCase() + t.slice(1)}</option>
                  ))}
                </select>
                <button
                  type="submit"
                  disabled={adding}
                  className="w-full py-1.5 bg-cipher-amber text-cipher-navy text-xs font-bold rounded hover:bg-amber-400 disabled:opacity-50"
                >
                  {adding ? 'Adding…' : 'Add Entity'}
                </button>
              </form>
            )}

            {entitiesLoading && <p className="text-cipher-secondary text-sm">Loading…</p>}
            {!entitiesLoading && entities.length === 0 && (
              <p className="text-cipher-secondary text-sm">No entities yet.</p>
            )}
            {!entitiesLoading && entities.map(entity => (
              <button
                key={entity.id}
                onClick={() => selectEntity(entity)}
                className={`w-full text-left px-3 py-2 rounded mb-1 transition-colors ${
                  selected?.id === entity.id
                    ? 'bg-cipher-border text-cipher-primary'
                    : 'hover:bg-cipher-border text-cipher-secondary hover:text-cipher-primary'
                }`}
              >
                <span className="text-sm font-medium">{entity.name}</span>
                <span className="text-xs text-cipher-muted ml-2">{entity.type}</span>
              </button>
            ))}
          </div>

          {/* OSINT panel */}
          <div className="bg-cipher-surface border border-cipher-border rounded-lg p-5">
            {!selected ? (
              <p className="text-cipher-secondary text-sm">Select an entity to view OSINT.</p>
            ) : (
              <>
                <div className="flex items-center justify-between mb-4">
                  <div>
                    <h2 className="text-cipher-primary font-semibold">{selected.name}</h2>
                    <p className="text-cipher-secondary text-xs mt-0.5">
                      {selected.type} · risk {selected.risk_score.toFixed(2)}
                    </p>
                  </div>
                  <button
                    onClick={runOsint}
                    disabled={searching}
                    className="px-3 py-1.5 bg-cipher-blue text-white text-xs font-bold rounded hover:bg-blue-500 transition-colors disabled:opacity-50"
                  >
                    {searching ? 'Searching…' : 'Run OSINT'}
                  </button>
                </div>

                {osintLoading && (
                  <div className="flex items-center gap-2 text-cipher-secondary text-sm">
                    <div className="w-3 h-3 border-2 border-cipher-blue border-t-transparent rounded-full animate-spin" />
                    <span>Loading results…</span>
                  </div>
                )}
                {!osintLoading && osintResults.length === 0 && (
                  <p className="text-cipher-secondary text-sm">No OSINT results yet. Click Run OSINT.</p>
                )}
                {!osintLoading && osintResults.length > 0 && (
                  <div className="space-y-3 overflow-y-auto max-h-[460px]">
                    {osintResults.map(r => (
                      <div key={r.id} className="border border-cipher-border rounded p-3">
                        <div className="flex items-center gap-2 mb-1">
                          <span className="text-cipher-amber text-xs font-mono font-bold uppercase">{r.source}</span>
                          <span className="text-cipher-muted text-xs">
                            {new Date(r.fetched_at).toLocaleDateString('en-GB')}
                          </span>
                        </div>
                        <a
                          href={r.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-cipher-blue text-sm hover:underline block mb-1"
                        >
                          {r.title}
                        </a>
                        {r.summary && (
                          <p className="text-cipher-secondary text-xs leading-relaxed">{r.summary}</p>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </>
            )}
          </div>
        </div>

        {/* Notes panel */}
        <div className="mt-6 bg-cipher-surface border border-cipher-border rounded-lg p-5">
          <h2 className="text-cipher-secondary text-xs font-mono font-bold tracking-widest uppercase mb-4">
            Encrypted Notes
          </h2>

          <form onSubmit={submitNote} className="mb-6 space-y-2">
            <textarea
              value={noteBody}
              onChange={e => setNoteBody(e.target.value)}
              placeholder="Add an encrypted note…"
              rows={3}
              className="w-full bg-cipher-navy border border-cipher-border rounded px-3 py-2 text-cipher-primary text-sm focus:outline-none focus:border-cipher-amber resize-none"
            />
            {noteSubmitError && (
              <p className="text-cipher-red text-xs">{noteSubmitError}</p>
            )}
            <button
              type="submit"
              disabled={submittingNote || !noteBody.trim()}
              className="px-4 py-1.5 bg-cipher-amber text-cipher-navy text-xs font-bold rounded hover:bg-amber-400 transition-colors disabled:opacity-50"
            >
              {submittingNote ? 'Saving…' : 'Save Note'}
            </button>
          </form>

          {notesLoading && (
            <div className="space-y-2">
              {[1, 2].map(i => (
                <div key={i} className="border border-cipher-border rounded p-3 animate-pulse">
                  <div className="h-3 bg-cipher-border rounded w-1/4 mb-2" />
                  <div className="h-4 bg-cipher-border rounded w-3/4" />
                </div>
              ))}
            </div>
          )}
          {notesError && (
            <div className="flex items-center gap-3 text-cipher-red text-sm">
              <span>Failed to load notes</span>
              <button onClick={loadNotes} className="underline hover:no-underline">Retry</button>
            </div>
          )}
          {!notesLoading && !notesError && notes.length === 0 && (
            <p className="text-cipher-secondary text-sm">No notes yet. Add one above.</p>
          )}
          {!notesLoading && !notesError && notes.length > 0 && (
            <div className="space-y-3">
              {notes.map(note => (
                <div key={note.id} className="border border-cipher-border rounded p-3">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="text-xs px-1.5 py-0.5 rounded font-mono font-bold border border-cipher-amber text-cipher-amber">
                      ENCRYPTED
                    </span>
                    <span className="text-cipher-muted text-xs">
                      {new Date(note.created_at).toLocaleString('en-GB', {
                        day: '2-digit', month: '2-digit', year: 'numeric',
                        hour: '2-digit', minute: '2-digit',
                      })}
                    </span>
                  </div>
                  <p className="text-cipher-primary text-sm leading-relaxed">{note.body}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  )
}
