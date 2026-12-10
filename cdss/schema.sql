CREATE TABLE IF NOT EXISTS requests (
    request_id INTEGER PRIMARY KEY,
    tenant TEXT NOT NULL,
    idempotency_key TEXT,
    body_hash TEXT NOT NULL,
    analysis_id TEXT NOT NULL UNIQUE,
    case_id TEXT NOT NULL,
    emr TEXT NOT NULL,
    profile TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE (tenant, idempotency_key)
);

CREATE TABLE IF NOT EXISTS analyses (
    analysis_id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL,
    provider TEXT NOT NULL,
    model TEXT NOT NULL,
    prompt_version TEXT NOT NULL,
    profile TEXT NOT NULL,
    status TEXT NOT NULL,
    duration_ms INTEGER NOT NULL DEFAULT 0,
    tokens_in INTEGER NOT NULL DEFAULT 0,
    tokens_out INTEGER NOT NULL DEFAULT 0,
    raw_output TEXT,
    error TEXT,
    analysis_json TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (analysis_id) REFERENCES requests (analysis_id)
);
