-- Initial schema for Retail Deposit Pricing Copilot (Use Case A v2).
-- Apply to an empty database (e.g. fresh Docker volume).

-- customers
CREATE TABLE customers (
  customer_id VARCHAR PRIMARY KEY,
  customer_segment VARCHAR NOT NULL DEFAULT 'STANDARD',
  tenure_months INTEGER NOT NULL DEFAULT 0,
  created_at TIMESTAMP DEFAULT NOW()
);

-- customer_signals (refreshed periodically)
CREATE TABLE customer_signals (
  customer_id VARCHAR NOT NULL REFERENCES customers (customer_id),
  avg_monthly_balance NUMERIC(15, 2) DEFAULT 0,
  local_transfer_count INTEGER DEFAULT 0,
  intl_remittance_count INTEGER DEFAULT 0,
  salary_credit_count INTEGER DEFAULT 0,
  product_holding_count INTEGER DEFAULT 0,
  has_investment_product BOOLEAN DEFAULT FALSE,
  signal_freshness_date DATE NOT NULL,
  updated_at TIMESTAMP DEFAULT NOW(),
  PRIMARY KEY (customer_id)
);

-- pricing_audit (immutable append-only log; no FK so rows survive customer removal)
CREATE TABLE pricing_audit (
  id SERIAL PRIMARY KEY,
  customer_id VARCHAR,
  product VARCHAR,
  deposit_amount NUMERIC(15, 2),
  base_rate NUMERIC(5, 4),
  relationship_score INTEGER,
  spread_tier VARCHAR,
  personalized_spread NUMERIC(5, 4),
  final_rate NUMERIC(5, 4),
  caps_applied JSONB,
  reason_codes JSONB,
  requested_at TIMESTAMP DEFAULT NOW()
);
