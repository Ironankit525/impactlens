-- Reference migration: run once as migration owner in Supabase SQL Editor.
-- No browser access. Keep impactlens out of Data API exposed schemas.
BEGIN;
CREATE SCHEMA impactlens;
REVOKE ALL ON SCHEMA impactlens FROM PUBLIC, anon, authenticated;
CREATE TABLE impactlens.dataset_versions (
  id uuid PRIMARY KEY,
  source_sha256 text NOT NULL CHECK (length(source_sha256)=64),
  mapping_version text NOT NULL,
  imported_at timestamptz NOT NULL DEFAULT now(),
  as_of timestamptz,
  manifest jsonb NOT NULL,
  UNIQUE(source_sha256, mapping_version)
);
CREATE TABLE impactlens.components (
  dataset_id uuid NOT NULL REFERENCES impactlens.dataset_versions(id),
  id text NOT NULL,
  name text NOT NULL,
  domain text,
  kind text,
  criticality text,
  attrs jsonb NOT NULL DEFAULT '{}',
  PRIMARY KEY(dataset_id,id)
);
CREATE TABLE impactlens.source_records (
  dataset_id uuid NOT NULL REFERENCES impactlens.dataset_versions(id),
  source_id text NOT NULL,
  record_kind text NOT NULL,
  sheet_name text NOT NULL,
  row_number integer NOT NULL CHECK (row_number>0),
  observed_at timestamptz,
  payload jsonb NOT NULL,
  PRIMARY KEY(dataset_id,source_id)
);
CREATE TABLE impactlens.dependencies (
  dataset_id uuid NOT NULL REFERENCES impactlens.dataset_versions(id),
  edge_id text NOT NULL,
  provider_id text NOT NULL,
  consumer_id text NOT NULL,
  dependency_kind text NOT NULL
    CHECK (dependency_kind IN ('hard','soft','unknown')),
  origin text NOT NULL
    CHECK (origin IN ('declared','telemetry','manual')),
  contract_key text, -- NULL means missing scope; never use '*' as a real contract
  attrs jsonb NOT NULL DEFAULT '{}',
  PRIMARY KEY(dataset_id,edge_id),
  FOREIGN KEY(dataset_id,provider_id)
    REFERENCES impactlens.components(dataset_id,id),
  FOREIGN KEY(dataset_id,consumer_id)
    REFERENCES impactlens.components(dataset_id,id)
);
CREATE INDEX dep_provider ON impactlens.dependencies(dataset_id,provider_id);
CREATE INDEX dep_consumer ON impactlens.dependencies(dataset_id,consumer_id);
CREATE TABLE impactlens.edge_evidence (
  dataset_id uuid NOT NULL,
  edge_id text NOT NULL,
  source_id text NOT NULL,
  PRIMARY KEY(dataset_id,edge_id,source_id),
  FOREIGN KEY(dataset_id,edge_id)
    REFERENCES impactlens.dependencies(dataset_id,edge_id),
  FOREIGN KEY(dataset_id,source_id)
    REFERENCES impactlens.source_records(dataset_id,source_id)
);
CREATE TABLE impactlens.rule_sets (
  dataset_id uuid NOT NULL REFERENCES impactlens.dataset_versions(id),
  id uuid NOT NULL,
  name text NOT NULL,
  mode text NOT NULL CHECK (mode IN ('benchmark','exploratory')),
  status text NOT NULL CHECK (status IN ('unverified','validated')),
  rules_sha256 text NOT NULL CHECK (length(rules_sha256)=64),
  definition jsonb NOT NULL,
  PRIMARY KEY(dataset_id,id)
);
CREATE TABLE impactlens.practice_changes (
  dataset_id uuid NOT NULL,
  change_id text NOT NULL,
  component_id text NOT NULL,
  source_id text NOT NULL,
  payload jsonb NOT NULL,
  PRIMARY KEY(dataset_id,change_id),
  FOREIGN KEY(dataset_id,component_id)
    REFERENCES impactlens.components(dataset_id,id),
  FOREIGN KEY(dataset_id,source_id)
    REFERENCES impactlens.source_records(dataset_id,source_id)
);
CREATE TABLE impactlens.simulation_runs (
  id uuid PRIMARY KEY,
  dataset_id uuid NOT NULL,
  rule_set_id uuid NOT NULL,
  component_id text NOT NULL,
  idempotency_key text NOT NULL UNIQUE,
  request_sha256 text NOT NULL CHECK (length(request_sha256)=64),
  request_json jsonb NOT NULL,
  result_json jsonb NOT NULL,
  result_schema_version integer NOT NULL DEFAULT 1,
  engine_version text NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  FOREIGN KEY(dataset_id,rule_set_id)
    REFERENCES impactlens.rule_sets(dataset_id,id),
  FOREIGN KEY(dataset_id,component_id)
    REFERENCES impactlens.components(dataset_id,id)
);
CREATE INDEX runs_dataset_time
  ON impactlens.simulation_runs(dataset_id,created_at DESC);
REVOKE ALL ON ALL TABLES IN SCHEMA impactlens FROM PUBLIC, anon, authenticated;
COMMIT;

-- Separate admin step: create LOGIN role impactlens_api with a generated
-- password via secure administration. Do not commit a password to this file.
-- Role must be non-superuser, NOBYPASSRLS, and not a member of postgres.
-- Run the grants below after creating that role:
-- GRANT USAGE ON SCHEMA impactlens TO impactlens_api;
-- GRANT SELECT ON ALL TABLES IN SCHEMA impactlens TO impactlens_api;
-- GRANT INSERT ON impactlens.simulation_runs TO impactlens_api;
-- No UPDATE/DELETE/import permissions for the API runtime role.
