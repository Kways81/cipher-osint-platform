export interface UserOut {
  id: string
  username: string
  email: string
  clearance_level: number
  is_active: boolean
  created_at: string
}

export interface CaseOut {
  id: string
  title: string
  description: string | null
  status: 'open' | 'closed' | 'archived'
  priority: 'low' | 'medium' | 'high' | 'critical'
  created_by: string
  assigned_to: string | null
  created_at: string
  updated_at: string
}

export interface StatsOut {
  open_cases: number
  closed_cases: number
  archived_cases: number
  total_cases: number
  total_entities: number
}

export interface ApiResponse<T> {
  data: T
  message: string
  success: boolean
}

export interface EntityOut {
  id: string
  case_id: string
  name: string
  type: string
  risk_score: number
  metadata: Record<string, unknown>
  created_at: string
  updated_at: string
}

export interface RelationshipOut {
  id: string
  entity_a: string
  entity_b: string
  relationship_type: string
  strength: number
  notes: string | null
  created_at: string
}

export interface OsintResultOut {
  id: string
  entity_id: string
  case_id: string
  source: string
  title: string
  url: string
  summary: string | null
  fetched_at: string
}

export interface AnalyticsRunOut {
  id: string
  case_id: string
  status: 'pending' | 'complete' | 'failed'
  network_paths: unknown[] | null
  error: string | null
  ran_at: string | null
  created_at: string
}

export interface EntityAnalytics {
  degree: number
  betweenness: number
  community: number
}

export interface TopEntity {
  id: string
  name: string
  type: string
  risk_score: number
  case_title: string
  case_id: string
}

export interface GlobalAnalyticsData {
  average_risk_score: number
  total_anomalies: number
  top_entities: TopEntity[]
}

export interface AnalyticsResultsData {
  run: AnalyticsRunOut | null
  entities: EntityOut[]
}

export interface NoteOut {
  id: string
  case_id: string
  body: string | null
  created_at: string
  updated_at: string
}
