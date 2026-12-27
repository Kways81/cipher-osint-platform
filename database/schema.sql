-- ============================================================
-- CIPHER — Intelligence Analysis Platform
-- Database Schema
-- PostgreSQL (Neon compatible)
-- ============================================================

-- Enable UUID generation
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ============================================================
-- USERS
-- Analyst accounts with clearance levels
-- ============================================================
CREATE TABLE users (
  id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  username          VARCHAR(50)  UNIQUE NOT NULL,
  email             VARCHAR(100) UNIQUE NOT NULL,
  password_hash     TEXT NOT NULL,
  clearance_level   INT  NOT NULL DEFAULT 1, -- 1=low, 2=medium, 3=high
  is_active         BOOLEAN NOT NULL DEFAULT TRUE,
  created_at        TIMESTAMP NOT NULL DEFAULT NOW(),
  updated_at        TIMESTAMP NOT NULL DEFAULT NOW()
);

-- ============================================================
-- CASES
-- Investigations managed by analysts
-- ============================================================
CREATE TABLE cases (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  title         VARCHAR(100) NOT NULL,
  description   TEXT,
  status        VARCHAR(20)  NOT NULL DEFAULT 'open',      -- open | closed | archived
  priority      VARCHAR(10)  NOT NULL DEFAULT 'low',       -- low | medium | high | critical
  created_by    UUID NOT NULL REFERENCES users(id) ON DELETE SET NULL,
  assigned_to   UUID REFERENCES users(id) ON DELETE SET NULL,
  created_at    TIMESTAMP NOT NULL DEFAULT NOW(),
  updated_at    TIMESTAMP NOT NULL DEFAULT NOW()
);

-- ============================================================
-- ENTITIES
-- People, organisations, locations, vehicles linked to a case
-- ============================================================
CREATE TABLE entities (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  case_id       UUID NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
  name          VARCHAR(150) NOT NULL,
  type          VARCHAR(20)  NOT NULL, -- person | organisation | location | vehicle | digital
  risk_score    FLOAT        NOT NULL DEFAULT 0.0 CHECK (risk_score >= 0.0 AND risk_score <= 1.0),
  metadata      JSONB        NOT NULL DEFAULT '{}',
  -- metadata examples:
  --   person:       { "age": 34, "nationality": "UK", "aliases": ["..."] }
  --   organisation: { "industry": "finance", "size": "large" }
  --   location:     { "lat": 51.5, "lng": -0.1, "address": "..." }
  --   vehicle:      { "plate": "AB12CDE", "make": "Ford" }
  --   digital:      { "ip": "1.2.3.4", "domain": "example.com" }
  created_at    TIMESTAMP NOT NULL DEFAULT NOW(),
  updated_at    TIMESTAMP NOT NULL DEFAULT NOW()
);

-- ============================================================
-- RELATIONSHIPS
-- Directional links between two entities
-- ============================================================
CREATE TABLE relationships (
  id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  entity_a            UUID NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
  entity_b            UUID NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
  relationship_type   VARCHAR(50) NOT NULL, -- associate | employer | employee | located_at | owns | communicates_with
  strength            FLOAT NOT NULL DEFAULT 1.0 CHECK (strength >= 0.0 AND strength <= 1.0),
  notes               TEXT,
  created_at          TIMESTAMP NOT NULL DEFAULT NOW(),
  CONSTRAINT no_self_relationship CHECK (entity_a <> entity_b)
);

-- ============================================================
-- INTEL REPORTS
-- Intelligence entries submitted per case
-- ============================================================
CREATE TABLE intel_reports (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  case_id       UUID NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
  title         VARCHAR(150),
  content       TEXT NOT NULL,
  source        VARCHAR(50) NOT NULL DEFAULT 'manual', -- manual | osint | news | social | intercept
  confidence    FLOAT NOT NULL DEFAULT 0.5 CHECK (confidence >= 0.0 AND confidence <= 1.0),
  created_by    UUID NOT NULL REFERENCES users(id) ON DELETE SET NULL,
  created_at    TIMESTAMP NOT NULL DEFAULT NOW()
);

-- ============================================================
-- NOTES
-- AES-256 encrypted analyst notes per case
-- ============================================================
CREATE TABLE notes (
  id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  case_id             UUID NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
  encrypted_content   TEXT NOT NULL, -- AES-256 encrypted at application layer
  iv                  TEXT NOT NULL, -- Initialisation vector for AES decryption
  created_by          UUID NOT NULL REFERENCES users(id) ON DELETE SET NULL,
  created_at          TIMESTAMP NOT NULL DEFAULT NOW(),
  updated_at          TIMESTAMP NOT NULL DEFAULT NOW()
);

-- ============================================================
-- OSINT RESULTS
-- Cached results from the Python OSINT scraping engine
-- ============================================================
CREATE TABLE osint_results (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  entity_id     UUID NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
  source        VARCHAR(50) NOT NULL, -- newsapi | wikipedia | whois | companies_house | twitter
  query_used    TEXT,
  raw_data      JSONB NOT NULL DEFAULT '{}',
  fetched_at    TIMESTAMP NOT NULL DEFAULT NOW()
);

-- ============================================================
-- ALERTS
-- System-generated or analyst-created alerts per case
-- ============================================================
CREATE TABLE alerts (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  case_id       UUID NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
  entity_id     UUID REFERENCES entities(id) ON DELETE SET NULL,
  message       TEXT NOT NULL,
  severity      VARCHAR(10) NOT NULL DEFAULT 'low', -- low | medium | high | critical
  is_read       BOOLEAN NOT NULL DEFAULT FALSE,
  created_at    TIMESTAMP NOT NULL DEFAULT NOW()
);

-- ============================================================
-- CASE TAGS
-- Flexible tagging system for cases
-- ============================================================
CREATE TABLE tags (
  id    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name  VARCHAR(50) UNIQUE NOT NULL
);

CREATE TABLE case_tags (
  case_id UUID NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
  tag_id  UUID NOT NULL REFERENCES tags(id) ON DELETE CASCADE,
  PRIMARY KEY (case_id, tag_id)
);

-- ============================================================
-- AUDIT LOG
-- Tracks all significant actions for accountability
-- ============================================================
CREATE TABLE audit_log (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id       UUID REFERENCES users(id) ON DELETE SET NULL,
  action        VARCHAR(100) NOT NULL, -- e.g. "created_case", "updated_entity", "viewed_note"
  target_type   VARCHAR(50),           -- e.g. "case", "entity", "note"
  target_id     UUID,
  metadata      JSONB DEFAULT '{}',
  created_at    TIMESTAMP NOT NULL DEFAULT NOW()
);

-- ============================================================
-- INDEXES
-- Optimise common query patterns
-- ============================================================

-- Cases
CREATE INDEX idx_cases_status       ON cases(status);
CREATE INDEX idx_cases_priority     ON cases(priority);
CREATE INDEX idx_cases_created_by   ON cases(created_by);

-- Entities
CREATE INDEX idx_entities_case_id   ON entities(case_id);
CREATE INDEX idx_entities_type      ON entities(type);
CREATE INDEX idx_entities_risk      ON entities(risk_score DESC);

-- Relationships
CREATE INDEX idx_relationships_a    ON relationships(entity_a);
CREATE INDEX idx_relationships_b    ON relationships(entity_b);

-- Intel reports
CREATE INDEX idx_intel_case_id      ON intel_reports(case_id);
CREATE INDEX idx_intel_source       ON intel_reports(source);

-- OSINT results
CREATE INDEX idx_osint_entity_id    ON osint_results(entity_id);
CREATE INDEX idx_osint_source       ON osint_results(source);

-- Alerts
CREATE INDEX idx_alerts_case_id     ON alerts(case_id);
CREATE INDEX idx_alerts_is_read     ON alerts(is_read);
CREATE INDEX idx_alerts_severity    ON alerts(severity);

-- Audit log
CREATE INDEX idx_audit_user_id      ON audit_log(user_id);
CREATE INDEX idx_audit_target       ON audit_log(target_type, target_id);

-- ============================================================
-- UPDATED_AT TRIGGER
-- Automatically updates updated_at on row change
-- ============================================================
CREATE OR REPLACE FUNCTION trigger_set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER set_updated_at_users
  BEFORE UPDATE ON users
  FOR EACH ROW EXECUTE FUNCTION trigger_set_updated_at();

CREATE TRIGGER set_updated_at_cases
  BEFORE UPDATE ON cases
  FOR EACH ROW EXECUTE FUNCTION trigger_set_updated_at();

CREATE TRIGGER set_updated_at_entities
  BEFORE UPDATE ON entities
  FOR EACH ROW EXECUTE FUNCTION trigger_set_updated_at();

CREATE TRIGGER set_updated_at_notes
  BEFORE UPDATE ON notes
  FOR EACH ROW EXECUTE FUNCTION trigger_set_updated_at();