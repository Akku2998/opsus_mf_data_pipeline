CREATE TABLE IF NOT EXISTS amcs (
    id BIGSERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS schemes (
    scheme_code INTEGER PRIMARY KEY,
    amc_id BIGINT NOT NULL REFERENCES amcs(id),
    isin_div_payout_growth TEXT,
    isin_div_reinvestment TEXT,
    scheme_name TEXT NOT NULL,
    sebi_category TEXT,
    plan TEXT,
    option TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS nav_values (
    scheme_code INTEGER NOT NULL REFERENCES schemes(scheme_code),
    nav_date DATE NOT NULL,
    nav NUMERIC(20, 8),
    source_file TEXT NOT NULL,
    is_duplicate BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY (scheme_code, nav_date)
);

ALTER TABLE nav_values
    ADD COLUMN IF NOT EXISTS is_duplicate BOOLEAN NOT NULL DEFAULT FALSE;

CREATE TABLE IF NOT EXISTS exclusions (
    scheme_code INTEGER NOT NULL,
    nav_date DATE NOT NULL,
    reason TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (scheme_code, nav_date, reason)
);

CREATE INDEX IF NOT EXISTS idx_nav_values_date
    ON nav_values(nav_date);

CREATE INDEX IF NOT EXISTS idx_schemes_amc
    ON schemes(amc_id);