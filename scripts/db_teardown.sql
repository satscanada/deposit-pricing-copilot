-- Drop all application tables (dev / reset only).
-- After running this, re-apply schema: scripts/migrations/001_initial_schema.sql

DROP TABLE IF EXISTS customer_signals;
DROP TABLE IF EXISTS pricing_audit;
DROP TABLE IF EXISTS customers;
