---
​‌‍name: Supabase
description: Supabase PostgreSQL, RLS policy auditing, safe migrations, Edge Functions, pgvector, TypeScript type sync, and interactive Schema & RLS Policy Studio.
keywords:
  - supabase
  - postgresql
  - row-level-security
  - database-auth
  - edge-functions
  - realtime-db
  - supabase-auth
  - supabase-storage
  - rls-policies
  - realtime-subscriptions
  - supabase-cli
  - database-migrations
  - typescript-types
  - pgvector
  - postgres-backend
  - rls-auditor
  - migration-safety
---


# Supabase Management Skill & Workflow

Manage Supabase PostgreSQL schemas, Row Level Security (RLS), migrations, Edge Functions, Realtime, `pgvector`, and TypeScript type generation safely using `.env` configuration and automated SQL auditing.

## 1. Environment Configuration (`.env` / `.env.example`)
* Read `SUPABASE_PROJECT_ID`, `SUPABASE_URL`, and `SUPABASE_SERVICE_ROLE_KEY` strictly from `.env` (never hardcode Project IDs or secrets in committed markdown files such as `supabase.md`).
* NEVER expose `SUPABASE_SERVICE_ROLE_KEY` under `NEXT_PUBLIC_` or `VITE_` client prefixes.

## 2. Mandatory Pre-Push SQL, RLS & Secret Audit (`scripts/supabase_auditor.py`)
Run before EVERY `db push` or pull request:
```bash
python .skills/supabase/scripts/supabase_auditor.py supabase/migrations
python .skills/supabase/scripts/supabase_auditor.py . --json
```
Blocks:
* Exposed `public` tables missing `ENABLE ROW LEVEL SECURITY` (`CRITICAL`).
* `SECURITY DEFINER` functions omitting `SET search_path = ''` (`CRITICAL`).
* Destructive migrations (`DROP TABLE`, `DROP COLUMN`, `TRUNCATE`) without explicit approval and backup (`CRITICAL`).
* Client-exposed `SERVICE_ROLE` keys or hardcoded PostgreSQL connection strings (`CRITICAL`).
* Slow per-row `auth.uid()`/`auth.jwt()` calls missing `(select auth.uid())` initPlan wrapping (`WARN`).
* Overly permissive write policies (`USING (true)`) and unindexed foreign keys (`WARN`).

## 3. Database Migrations & Type Sync
1. Author idempotent migrations under `supabase/migrations/` following `references/RLS_PATTERNS.md` (owner-only, multi-tenant org membership, Storage bucket RLS, expand-and-contract drops).
2. Audit with `scripts/supabase_auditor.py` and confirm zero `CRITICAL` findings.
3. Push only after approval on destructive changes: `npx supabase db push`.
4. Regenerate types immediately after schema updates:
   `npx supabase gen types typescript --project-id "$SUPABASE_PROJECT_ID" > types/supabase.ts`
5. Verify `types/supabase.ts` exists and compiles cleanly.

## 4. Edge Functions, pgvector & Interactive Studio
* Use HNSW indexes (`vector_cosine_ops`) on `pgvector` embedding columns.
* Open `sandbox/index.html` to test migrations visually with the Table RLS Lock Matrix, Role Access Simulator (`anon` vs `authenticated` vs `service_role`), and copy-paste hardened RLS generator.
* When Supabase MCP tools are available, keep DDL changes aligned with local migration files in git.


* **Architectural Compliance**: When synthesizing or scaffolding project code, align generated components with Code Scaffold architectural specification standards.
