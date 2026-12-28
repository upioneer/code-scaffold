# Supabase

**Version:** 5

**Target:** `.skills/supabase`

**Category:** Data, Databases & Storage

**Keywords:** `supabase`, `postgresql`, `row-level-security`, `database-auth`, `edge-functions`, `realtime-db`, `supabase-auth`, `supabase-storage`, `rls-policies`, `realtime-subscriptions`, `supabase-cli`, `database-migrations`, `typescript-types`, `pgvector`, `postgres-backend`, `rls-auditor`, `migration-safety`

## Description
Supabase PostgreSQL, RLS policy auditing, safe migrations, Edge Functions, pgvector, TypeScript type sync, and interactive Schema & RLS Policy Studio.

## Capabilities & Use Cases
* **Zero Dependency SQL, RLS & Secret Auditor (`scripts/supabase_auditor.py`):** Scans `supabase/migrations/*.sql` and frontend source files for missing `ENABLE ROW LEVEL SECURITY`, per row `auth.uid()` initPlan slowdowns, permissive `USING (true)` write rules, `SECURITY DEFINER` functions lacking `SET search_path = ''`, unindexed foreign keys, destructive `DROP`/`TRUNCATE` statements, and client exposed `SERVICE_ROLE` keys
* **Battle Tested RLS & Migration Patterns (`references/RLS_PATTERNS.md`):** Ready to use SQL templates for owner only tables, multi tenant org membership, Storage bucket folders, locked `SECURITY DEFINER` helpers, `pgvector` HNSW indexes, and expand and contract zero downtime migrations
* **Interactive Schema & RLS Policy Studio (`sandbox/index.html`):** Visual Table RLS Lock Matrix (`LOCKED` / `OFF`), role simulator (`anon` vs `authenticated` vs `service_role`), live browser audit runner, and copy paste hardened RLS SQL generator
* **Environment Centric Config:** Replaces legacy `supabase.md` references with strict `.env` and `.env.example` project and secret hygiene
* **Migration & Type Sync Workflows:** Safe `npx supabase db push` orchestration paired with immediate `npx supabase gen types typescript` sync into `types/supabase.ts`

## Usage
This skill is built for the Code Scaffold engine. Please refer to the `SKILL.md` file inside this directory for the deep integration guidelines and agentic methodologies.

## Changelog
* **v5** : Added zero dependency SQL/RLS/secret auditor (`scripts/supabase_auditor.py` with self tests), `references/RLS_PATTERNS.md`, interactive Schema & RLS Policy Studio (`sandbox/index.html`, `hasSandbox: true`), and replaced legacy `supabase.md` config guidance with `.env` hygiene.
* **v4** : Removed orphaned duplicate frontmatter block from SKILL.md body and normalized LF line endings.
* **v3** : Applied the SkillForge Keyword Contract: discovery keywords standardized to the 15 to 30 term lexicon with the skill slug first, mirrored identically across the manifest, readme badge, SKILL frontmatter, and registry index
* **v2** : Expanded capability descriptions
* **v1** : Core skill implementation
