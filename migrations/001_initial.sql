-- Access Observability — initial schema
-- Raw events retained for 90 days; summaries kept indefinitely

CREATE TABLE IF NOT EXISTS access_event (
    id          BIGSERIAL PRIMARY KEY,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    page        TEXT NOT NULL,
    referrer    TEXT,
    lang        TEXT,
    device      TEXT CHECK (device IN ('mobile', 'desktop', 'unknown')) DEFAULT 'unknown',
    tz          TEXT,
    country     TEXT,
    city        TEXT
);

CREATE INDEX IF NOT EXISTS idx_access_event_created_at ON access_event (created_at DESC);
CREATE INDEX IF NOT EXISTS idx_access_event_page       ON access_event (page);

CREATE TABLE IF NOT EXISTS access_daily_summary (
    id      SERIAL PRIMARY KEY,
    date    DATE UNIQUE NOT NULL,
    total   INT NOT NULL DEFAULT 0,
    mobile  INT NOT NULL DEFAULT 0,
    desktop INT NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS access_page_summary (
    id      SERIAL PRIMARY KEY,
    date    DATE NOT NULL,
    page    TEXT NOT NULL,
    visits  INT NOT NULL DEFAULT 0,
    UNIQUE (date, page)
);

CREATE TABLE IF NOT EXISTS access_country_summary (
    id      SERIAL PRIMARY KEY,
    date    DATE NOT NULL,
    country TEXT NOT NULL,
    visits  INT NOT NULL DEFAULT 0,
    UNIQUE (date, country)
);
