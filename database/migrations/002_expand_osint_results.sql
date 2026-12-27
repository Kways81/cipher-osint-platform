-- Phase 3: Replace osint_results with structured OSINT output columns
-- Run against production Neon DB. Tests use create_all() so they don't need this.

ALTER TABLE osint_results DROP COLUMN IF EXISTS query_used;
ALTER TABLE osint_results DROP COLUMN IF EXISTS raw_data;
ALTER TABLE osint_results ADD COLUMN IF NOT EXISTS case_id UUID REFERENCES cases(id) ON DELETE CASCADE;
ALTER TABLE osint_results ADD COLUMN IF NOT EXISTS title VARCHAR(300);
ALTER TABLE osint_results ADD COLUMN IF NOT EXISTS url VARCHAR(500);
ALTER TABLE osint_results ADD COLUMN IF NOT EXISTS summary TEXT;

-- Backfill required NOT NULL columns for any existing rows (there should be none in dev)
UPDATE osint_results SET case_id = (SELECT case_id FROM entities WHERE entities.id = osint_results.entity_id) WHERE case_id IS NULL;
UPDATE osint_results SET title = 'unknown' WHERE title IS NULL;
UPDATE osint_results SET url = 'unknown' WHERE url IS NULL;

ALTER TABLE osint_results ALTER COLUMN case_id SET NOT NULL;
ALTER TABLE osint_results ALTER COLUMN title SET NOT NULL;
ALTER TABLE osint_results ALTER COLUMN url SET NOT NULL;

ALTER TABLE osint_results ADD CONSTRAINT uq_osint_entity_source_url
  UNIQUE (entity_id, source, url);
