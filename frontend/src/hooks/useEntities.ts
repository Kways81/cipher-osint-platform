import { useState, useCallback, useEffect } from 'react'
import client from '../api/client'
import type { EntityOut, RelationshipOut, ApiResponse } from '../types'

export function useEntities(caseId: string | null) {
  const [entities, setEntities] = useState<EntityOut[]>([])
  const [relationships, setRelationships] = useState<RelationshipOut[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(false)

  const load = useCallback(() => {
    if (!caseId) return
    setLoading(true)
    setError(false)
    Promise.all([
      client.get<ApiResponse<EntityOut[]>>(`/entities?case_id=${caseId}`),
      client.get<ApiResponse<RelationshipOut[]>>(`/relationships?case_id=${caseId}`),
    ])
      .then(([entitiesRes, relsRes]) => {
        setEntities(entitiesRes.data.data)
        setRelationships(relsRes.data.data)
      })
      .catch(() => setError(true))
      .finally(() => setLoading(false))
  }, [caseId])

  useEffect(() => {
    load()
  }, [load])

  return { entities, relationships, loading, error, reload: load }
}
