#!/usr/bin/env python3
"""
React 19 Modernization & Anti-Pattern Auditor (Code Scaffold)
Zero-dependency Python stdlib scanner for .tsx, .jsx, .ts, and .js files.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
from typing import Any


def audit_react_text(text: str, source: str = "Component.tsx") -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []

    # 1. Deprecated React.forwardRef / forwardRef
    if re.search(r"\b(?:React\.)?forwardRef\s*(?:<[^>]*>)?\s*\(", text):
        findings.append({
            "severity": "WARN",
            "rule": "deprecated-forwardref",
            "source": source,
            "message": "`forwardRef` is deprecated in React 19: pass `ref` directly as a normal component prop.",
            "fix": "Remove `forwardRef(...)` and declare `ref?: React.Ref<HTMLInputElement>` in props.",
        })

    # 2. Removed defaultProps / propTypes on function components
    if re.search(r"\.defaultProps\s*=", text):
        findings.append({
            "severity": "CRITICAL",
            "rule": "removed-defaultprops",
            "source": source,
            "message": "`.defaultProps` on function components is removed in React 19.",
            "fix": "Use ES6 default parameter destructuring: `function Card({ size = 'md' }: Props)`.",
        })
    if re.search(r"\.propTypes\s*=", text):
        findings.append({
            "severity": "CRITICAL",
            "rule": "removed-proptypes",
            "source": source,
            "message": "`.propTypes` runtime checks are ignored/removed in React 19.",
            "fix": "Replace with TypeScript interfaces and Zod runtime schemas at boundaries.",
        })

    # 3. Legacy <Context.Provider>
    if re.search(r"<[A-Za-z0-9_]+\.Provider\b", text):
        findings.append({
            "severity": "INFO",
            "rule": "legacy-context-provider",
            "source": source,
            "message": "Legacy `<Context.Provider value={...}>` syntax can be simplified in React 19.",
            "fix": "Render `<Context value={...}>` directly.",
        })

    # 4. useEffect data-fetching waterfall
    for m in re.finditer(r"useEffect\s*\([\s\S]{0,420}?(?:\bfetch\s*\(|\baxios\.)", text):
        findings.append({
            "severity": "WARN",
            "rule": "useeffect-fetch-waterfall",
            "source": source,
            "message": "Data fetching inside `useEffect` creates loading waterfalls and race conditions.",
            "fix": "Move reads into a Server Component, TanStack Query, or React 19 `use(promise)` with `<Suspense>`.",
        })

    # 5. Manual memoization candidates under React Compiler
    memo_hits = len(re.findall(r"\b(?:useMemo|useCallback|React\.memo)\s*\(", text))
    if memo_hits >= 3:
        findings.append({
            "severity": "INFO",
            "rule": "manual-memo-count",
            "source": source,
            "message": f"Found {memo_hits} manual `useMemo`/`useCallback`/`React.memo` calls (review for removal when React Compiler is active).",
            "fix": "Enable React Compiler (`babel-plugin-react-compiler`) and drop redundant manual memoization.",
        })

    # 6. Top-level 'use client' tracking
    if re.match(r"^\s*['\"]use client['\"]", text):
        findings.append({
            "severity": "INFO",
            "rule": "use-client-boundary",
            "source": source,
            "message": "File declares top-level `'use client'`: keep interactive client leaves as small as possible.",
            "fix": "Push static layout/fetching up into Server Components and pass data down as props.",
        })
    return findings


def audit_path(target: pathlib.Path) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    exts = {".tsx", ".jsx", ".ts", ".js"}
    files = [target] if target.is_file() else [
        p for p in target.rglob("*") if p.is_file() and p.suffix.lower() in exts and "node_modules" not in p.parts and "dist" not in p.parts
    ]
    for f in files:
        findings.extend(audit_react_text(f.read_text(encoding="utf-8", errors="replace"), str(f)))
    return {
        "files_scanned": len(files),
        "critical": sum(1 for x in findings if x["severity"] == "CRITICAL"),
        "warn": sum(1 for x in findings if x["severity"] == "WARN"),
        "info": sum(1 for x in findings if x["severity"] == "INFO"),
        "passed": all(x["severity"] != "CRITICAL" for x in findings),
        "findings": findings,
    }


def run_self_test() -> int:
    print("[react_audit] Running self-tests...")
    sample = """'use client';
    const Input = React.forwardRef((props, ref) => <input ref={ref} {...props} />);
    Input.defaultProps = { type: 'text' };
    Input.propTypes = {};
    function View() {
      useEffect(() => { fetch('/api/me'); }, []);
      const a = useMemo(() => 1, []);
      const b = useCallback(() => 2, []);
      const c = useMemo(() => 3, []);
      return <ThemeContext.Provider value="dark"><Input /></ThemeContext.Provider>;
    }"""
    rules = {f["rule"] for f in audit_react_text(sample, "Legacy.tsx")}
    for r in ("deprecated-forwardref", "removed-defaultprops", "removed-proptypes", "legacy-context-provider", "useeffect-fetch-waterfall", "manual-memo-count", "use-client-boundary"):
        assert r in rules, f"Missing expected rule {r} in {rules}"
    print(f"  [OK] Caught all 7 React 19 patterns: {sorted(rules)}")

    clean = "export function Input({ ref, label = 'Name' }: { ref?: React.Ref<HTMLInputElement>; label?: string }) { return <input ref={ref} aria-label={label} />; }"
    assert not audit_react_text(clean, "Modern.tsx")
    print("  [OK] Clean React 19 component returned 0 findings")
    print("[react_audit] ALL SELF-TESTS PASSED.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Code Scaffold React 19 Modernization Auditor")
    parser.add_argument("path", nargs="?", type=pathlib.Path, default=pathlib.Path("."), help="Source file or directory")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parser.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = parser.parse_args()
    if args.self_test:
        return run_self_test()
    res = audit_path(args.path)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(f"Scanned {res['files_scanned']} file(s): {res['critical']} CRITICAL, {res['warn']} WARN, {res['info']} INFO")
        for f in res["findings"]:
            print(f"  [{f['severity']}] {f['rule']} ({f['source']}): {f['message']}")
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
