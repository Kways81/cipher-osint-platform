CREATE TABLE IF NOT EXISTS analytics_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    case_id UUID NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
    status VARCHAR(10) NOT NULL DEFAULT 'pending',
    network_paths JSONB,
    error TEXT,
    ran_at TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_analytics_runs_case_id ON analytics_runs(case_id);
CREATE INDEX IF NOT EXISTS idx_analytics_runs_status ON analytics_runs(status);
