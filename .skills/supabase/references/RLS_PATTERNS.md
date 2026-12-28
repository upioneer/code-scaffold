# Supabase RLS, Security & Performance Patterns

All migrations MUST enable Row Level Security (`ENABLE ROW LEVEL SECURITY`) on every exposed `public` table and wrap `auth.uid()` / `auth.jwt()` calls in `(select ...)` so Postgres evaluates them once per query (`initPlan`).

---

## 1. Environment Keys (`.env` / `.env.example` Only)

Never store Project IDs, URLs, or secrets in committed markdown files like `supabase.md`.

```env
SUPABASE_PROJECT_ID=
SUPABASE_URL=
NEXT_PUBLIC_SUPABASE_URL=
NEXT_PUBLIC_SUPABASE_ANON_KEY=
# Server-only: NEVER prefix with NEXT_PUBLIC_ or VITE_
SUPABASE_SERVICE_ROLE_KEY=
```

---

## 2. Owner-Only Table Policy

```sql
CREATE TABLE public.notes (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  body text NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX notes_user_id_idx ON public.notes (user_id);
ALTER TABLE public.notes ENABLE ROW LEVEL SECURITY;

CREATE POLICY "notes_owner_select" ON public.notes
  FOR SELECT TO authenticated
  USING ((select auth.uid()) = user_id);

CREATE POLICY "notes_owner_insert" ON public.notes
  FOR INSERT TO authenticated
  WITH CHECK ((select auth.uid()) = user_id);

CREATE POLICY "notes_owner_update" ON public.notes
  FOR UPDATE TO authenticated
  USING ((select auth.uid()) = user_id)
  WITH CHECK ((select auth.uid()) = user_id);

CREATE POLICY "notes_owner_delete" ON public.notes
  FOR DELETE TO authenticated
  USING ((select auth.uid()) = user_id);
```

---

## 3. Multi-Tenant Organization Policy

```sql
CREATE POLICY "docs_org_member_select" ON public.documents
  FOR SELECT TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM public.org_members m
      WHERE m.org_id = documents.org_id
        AND m.user_id = (select auth.uid())
    )
  );
```

Index both `documents(org_id)` and `org_members(org_id, user_id)` for fast index scans.

---

## 4. Storage Bucket RLS (Per-User Folder)

```sql
CREATE POLICY "avatars_owner_write" ON storage.objects
  FOR INSERT TO authenticated
  WITH CHECK (
    bucket_id = 'avatars'
    AND (storage.foldername(name))[1] = (select auth.uid())::text
  );
```

---

## 5. Safe `SECURITY DEFINER` Function

Always lock `search_path` to empty string and schema-qualify every object:

```sql
CREATE OR REPLACE FUNCTION public.current_org_role(p_org_id uuid)
RETURNS text
LANGUAGE sql
STABLE
SECURITY DEFINER
SET search_path = ''
AS $$
  SELECT m.role
  FROM public.org_members AS m
  WHERE m.org_id = p_org_id
    AND m.user_id = (select auth.uid());
$$;
```

---

## 6. pgvector HNSW Index Pattern

```sql
CREATE EXTENSION IF NOT EXISTS vector;

ALTER TABLE public.embeddings ADD COLUMN embedding vector(1536);

CREATE INDEX embeddings_hnsw_idx
  ON public.embeddings
  USING hnsw (embedding vector_cosine_ops);
```

---

## 7. Expand-and-Contract Safe Migrations

Never push destructive `DROP TABLE`, `DROP COLUMN`, or `TRUNCATE` directly in one release:
1. Deploy app code that stops reading/writing the old column.
2. Add new nullable column, backfill in batches, add constraints (`NOT VALID` then `VALIDATE CONSTRAINT`).
3. Only drop the legacy column after confirming rollback is no longer needed and user approves.
