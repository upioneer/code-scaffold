#!/usr/bin/env python3
"""
Supabase SQL, RLS & Secret Leak Auditor (Code Scaffold)
Zero-dependency Python stdlib scanner for supabase/migrations/*.sql and frontend sources.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import tempfile
from typing import Any


def audit_sql_text(sql: str, source: str = "migration.sql") -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    # Strip SQL comments
    clean = re.sub(r"--[^\n]*", "", sql)
    clean = re.sub(r"/\*[\s\S]*?\*/", "", clean)

    # 1. Tables created without ENABLE ROW LEVEL SECURITY
    tables = re.findall(r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?(?:public\.)?\"?([a-zA-Z_][a-zA-Z0-9_]*)\"?", clean, re.I)
    rls_enabled = {
        m.lower()
        for m in re.findall(r"ALTER\s+TABLE\s+(?:ONLY\s+)?(?:public\.)?\"?([a-zA-Z_][a-zA-Z0-9_]*)\"?\s+ENABLE\s+ROW\s+LEVEL\s+SECURITY", clean, re.I)
    }
    for tbl in dict.fromkeys(t.lower() for t in tables):
        if tbl not in rls_enabled:
            findings.append({
                "severity": "CRITICAL",
                "rule": "rls-disabled",
                "source": source,
                "message": f"Table `public.{tbl}` created without `ENABLE ROW LEVEL SECURITY` (exposed to anon/public roles).",
                "fix": f"ALTER TABLE public.{tbl} ENABLE ROW LEVEL SECURITY;",
            })

    # 2. Slow per-row auth.uid() / auth.jwt() inside CREATE POLICY
    for m in re.finditer(r"CREATE\s+POLICY\s+\"?([^\"\n]+?)\"?\s+ON\s+[\s\S]*?;", clean, re.I):
        pol_name = m.group(1).strip()
        body = m.group(0)
        if re.search(r"(?<!select\s)\bauth\.(uid|jwt|role)\s*\(\)", body, re.I):
            if not re.search(r"\(\s*select\s+auth\.(uid|jwt|role)\s*\(\)\s*\)", body, re.I):
                findings.append({
                    "severity": "WARN",
                    "rule": "rls-initplan-auth-uid",
                    "source": source,
                    "message": f"Policy `{pol_name}` calls `auth.uid()`/`auth.jwt()` directly per row instead of `(select auth.uid())`.",
                    "fix": "Wrap auth calls in `(select auth.uid())` so Postgres evaluates once per query (initPlan).",
                })
        # 3. Overly permissive write policies
        if re.search(r"\bFOR\s+(ALL|INSERT|UPDATE|DELETE)\b", body, re.I) and re.search(r"(USING|WITH\s+CHECK)\s*\(\s*true\s*\)", body, re.I):
            findings.append({
                "severity": "WARN",
                "rule": "rls-permissive-write",
                "source": source,
                "message": f"Policy `{pol_name}` permits unrestricted writes with `USING (true)` or `WITH CHECK (true)`.",
                "fix": "Scope policies to `(select auth.uid()) = user_id` or an explicit tenant membership check.",
            })

    # 4. SECURITY DEFINER missing SET search_path = ''
    for m in re.finditer(r"CREATE\s+(?:OR\s+REPLACE\s+)?FUNCTION\s+([a-zA-Z0-9_.\"]+)[\s\S]*?SECURITY\s+DEFINER[\s\S]*?(?:\$\$[\s\S]*?\$\$|;)", clean, re.I):
        fn_name = m.group(1)
        block = m.group(0)
        if not re.search(r"SET\s+search_path\s*=\s*(?:''|\"\")", block, re.I):
            findings.append({
                "severity": "CRITICAL",
                "rule": "sec-definer-search-path",
                "source": source,
                "message": f"SECURITY DEFINER function `{fn_name}` omits `SET search_path = ''` (search-path hijacking risk).",
                "fix": "Add `SET search_path = ''` and schema-qualify all object references inside the function.",
            })

    # 5. Foreign keys without index
    indexed_cols = set(
        m.group(1).lower()
        for m in re.finditer(r"CREATE\s+(?:UNIQUE\s+)?INDEX\s+\S+\s+ON\s+\S+\s*\(([^)]+)\)", clean, re.I)
    )
    for m in re.finditer(r"([a-zA-Z_][a-zA-Z0-9_]*)\s+[^\n,;]*REFERENCES\s+", clean, re.I):
        col = m.group(1).lower()
        if not any(col in ic for ic in indexed_cols):
            findings.append({
                "severity": "WARN",
                "rule": "unindexed-fk",
                "source": source,
                "message": f"Foreign key column `{col}` has no matching `CREATE INDEX` in this migration.",
                "fix": f"Add `CREATE INDEX ON public.<table> ({col});` to avoid sequential scans on deletes/joins.",
            })

    # 6. Destructive SQL operations
    for pat, label in (
        (r"\bDROP\s+TABLE\b", "DROP TABLE"),
        (r"\bDROP\s+COLUMN\b", "DROP COLUMN"),
        (r"\bTRUNCATE\b", "TRUNCATE"),
    ):
        if re.search(pat, clean, re.I):
            findings.append({
                "severity": "CRITICAL",
                "rule": "destructive-migration",
                "source": source,
                "message": f"Destructive statement `{label}` detected: requires explicit human confirmation and backup before push.",
                "fix": "Confirm data retention or switch to an expand-and-contract two-step migration.",
            })
    return findings


def audit_app_text(text: str, source: str) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    if re.search(r"(NEXT_PUBLIC_|VITE_|PUBLIC_)[A-Z0-9_]*SERVICE_ROLE", text):
        findings.append({
            "severity": "CRITICAL",
            "rule": "client-service-role-leak",
            "source": source,
            "message": "Service-role key referenced via public client env prefix (`NEXT_PUBLIC_`/`VITE_`).",
            "fix": "Keep `SUPABASE_SERVICE_ROLE_KEY` strictly server-side (Edge Functions, Server Actions, API routes).",
        })
    if re.search(r"postgres(?:ql)?://[^:\s]+:[^@\s]+@", text, re.I):
        findings.append({
            "severity": "CRITICAL",
            "rule": "hardcoded-db-uri",
            "source": source,
            "message": "Hardcoded PostgreSQL connection string with embedded credentials detected.",
            "fix": "Move database URI into `.env` and read from `process.env.DATABASE_URL`.",
        })
    return findings


def audit_path(target: pathlib.Path) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    files_scanned = 0
    candidates = [target] if target.is_file() else [p for p in target.rglob("*") if p.is_file() and "node_modules" not in p.parts and ".git" not in p.parts]
    for p in candidates:
        ext = p.suffix.lower()
        if ext == ".sql":
            files_scanned += 1
            findings.extend(audit_sql_text(p.read_text(encoding="utf-8", errors="replace"), str(p)))
        elif ext in (".ts", ".tsx", ".js", ".jsx", ".mjs", ".env"):
            if p.name == ".env.example":
                continue
            files_scanned += 1
            findings.extend(audit_app_text(p.read_text(encoding="utf-8", errors="replace"), str(p)))
    summary = {
        "files_scanned": files_scanned,
        "critical": sum(1 for f in findings if f["severity"] == "CRITICAL"),
        "warn": sum(1 for f in findings if f["severity"] == "WARN"),
        "info": sum(1 for f in findings if f["severity"] == "INFO"),
        "passed": all(f["severity"] != "CRITICAL" for f in findings),
        "findings": findings,
    }
    return summary


def run_self_test() -> int:
    print("[supabase_auditor] Running self-tests...")
    bad_sql = """
    CREATE TABLE public.orders (
      id uuid PRIMARY KEY,
      org_id uuid REFERENCES public.orgs(id)
    );
    CREATE POLICY "open_writes" ON public.orders FOR ALL USING (true);
    CREATE POLICY "slow_read" ON public.orders FOR SELECT USING (auth.uid() = org_id);
    CREATE FUNCTION public.do_admin() RETURNS void LANGUAGE plpgsql SECURITY DEFINER AS $$ BEGIN END; $$;
    DROP TABLE public.legacy_logs;
    """
    f_bad = {f["rule"] for f in audit_sql_text(bad_sql, "bad.sql")}
    for r in ("rls-disabled", "rls-permissive-write", "rls-initplan-auth-uid", "sec-definer-search-path", "unindexed-fk", "destructive-migration"):
        assert r in f_bad, f"Missing expected rule {r} in {f_bad}"
    print(f"  [OK] Caught all 6 SQL anti-patterns: {sorted(f_bad)}")

    good_sql = """
    CREATE TABLE public.notes (id uuid PRIMARY KEY, user_id uuid NOT NULL REFERENCES auth.users(id));
    CREATE INDEX notes_user_id_idx ON public.notes (user_id);
    ALTER TABLE public.notes ENABLE ROW LEVEL SECURITY;
    CREATE POLICY "notes_owner" ON public.notes FOR SELECT USING ((select auth.uid()) = user_id);
    """
    f_good = audit_sql_text(good_sql, "good.sql")
    assert not f_good, f"Expected 0 findings on clean SQL, got {f_good}"
    print("  [OK] Clean SQL returned 0 findings")

    f_leak = {f["rule"] for f in audit_app_text("const k = process.env.NEXT_PUBLIC_SUPABASE_SERVICE_ROLE_KEY;", "app.ts")}
    assert "client-service-role-leak" in f_leak
    print("  [OK] Caught client service-role leak")
    print("[supabase_auditor] ALL SELF-TESTS PASSED.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Code Scaffold Supabase SQL, RLS & Secret Auditor")
    parser.add_argument("path", nargs="?", type=pathlib.Path, default=pathlib.Path("."), help="SQL file or project directory to scan")
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    parser.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = parser.parse_args()
    if args.self_test:
        return run_self_test()
    res = audit_path(args.path)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(f"Scanned {res['files_scanned']} file(s): {res['critical']} CRITICAL, {res['warn']} WARN")
        for f in res["findings"]:
            print(f"  [{f['severity']}] {f['rule']} ({f['source']}): {f['message']}")
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
