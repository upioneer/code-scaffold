#!/usr/bin/env python3
"""
Marp Slide Overflow Linter & Standalone HTML Deck Exporter (Code Scaffold)
Zero-dependency Python stdlib CLI for auditing and building Marp Markdown decks.
"""

from __future__ import annotations

import argparse
import html
import json
import pathlib
import re
from typing import Any


def split_marp_deck(md: str) -> tuple[dict[str, str], list[str]]:
    meta: dict[str, str] = {}
    body = md
    fm = re.match(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n?", md)
    if fm:
        for line in fm.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip().lower()] = v.strip()
        body = md[fm.end():]
    slides = [s.strip() for s in re.split(r"(?m)^\s*---\s*$", body) if s.strip()]
    return meta, slides


def lint_deck(md: str, base_dir: pathlib.Path | None = None) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    meta, slides = split_marp_deck(md)

    if meta.get("marp", "").lower() != "true":
        findings.append({
            "severity": "CRITICAL",
            "rule": "missing-marp-directive",
            "slide": 0,
            "message": "Frontmatter is missing `marp: true`.",
        })

    # Check cramped --- separators (no blank line before/after)
    if re.search(r"(?m)[^\r\n]\r?\n---\r?\n[^\r\n]", md[md.find("---", 3) + 3:] if md.startswith("---") else md):
        findings.append({
            "severity": "WARN",
            "rule": "cramped-slide-break",
            "slide": 0,
            "message": "One or more `---` slide breaks lack blank lines before/after.",
        })

    slide_stats = []
    notes_count = 0
    for idx, slide in enumerate(slides, 1):
        notes = re.findall(r"<!--([\s\S]*?)-->", slide)
        if notes:
            notes_count += 1
        visible = re.sub(r"<!--[\s\S]*?-->", "", slide)
        code_blocks = re.findall(r"```[\s\S]*?```", visible)
        code_lines = sum(len(cb.splitlines()) - 2 for cb in code_blocks)
        prose = re.sub(r"```[\s\S]*?```", "", visible)
        words = len(re.findall(r"\b\w+\b", prose))
        bullets = len(re.findall(r"(?m)^\s*(?:[\*\-\+]|\d+\.)\s+", prose))

        status = "OK"
        if words > 95 or bullets > 7 or code_lines > 20:
            status = "OVERFLOW"
            findings.append({
                "severity": "WARN",
                "rule": "slide-overflow-risk",
                "slide": idx,
                "message": f"Slide {idx} is likely to overflow 16:9 ({words} words, {bullets} bullets, {code_lines} code lines).",
            })
        elif words > 70 or bullets > 5 or code_lines > 14:
            status = "DENSE"

        if base_dir is not None:
            for img_m in re.finditer(r"!\[[^\]]*\]\(([^)\s]+)\)", visible):
                ref = img_m.group(1)
                if not re.match(r"^(?:https?:|data:)", ref, re.I):
                    if not (base_dir / ref).exists():
                        findings.append({
                            "severity": "CRITICAL",
                            "rule": "broken-image-link",
                            "slide": idx,
                            "message": f"Slide {idx} references missing local image `{ref}`.",
                        })

        slide_stats.append({
            "slide": idx,
            "words": words,
            "bullets": bullets,
            "code_lines": code_lines,
            "has_notes": bool(notes),
            "status": status,
        })

    if slides and notes_count == 0:
        findings.append({
            "severity": "INFO",
            "rule": "no-speaker-notes",
            "slide": 0,
            "message": "No speaker notes (`<!-- ... -->`) found on any slide.",
        })

    return {
        "slide_count": len(slides),
        "notes_coverage_pct": round((notes_count / len(slides)) * 100, 1) if slides else 0.0,
        "critical": sum(1 for f in findings if f["severity"] == "CRITICAL"),
        "warn": sum(1 for f in findings if f["severity"] == "WARN"),
        "info": sum(1 for f in findings if f["severity"] == "INFO"),
        "passed": all(f["severity"] != "CRITICAL" for f in findings),
        "slides": slide_stats,
        "findings": findings,
    }


def _md_to_simple_html(slide: str) -> str:
    s = re.sub(r"<!--[\s\S]*?-->", "", slide).strip()
    out = []
    in_list = False
    for line in s.splitlines():
        if line.startswith("# "):
            if in_list: out.append("</ul>"); in_list = False
            out.append(f"<h1>{html.escape(line[2:])}</h1>")
        elif line.startswith("## "):
            if in_list: out.append("</ul>"); in_list = False
            out.append(f"<h2>{html.escape(line[3:])}</h2>")
        elif re.match(r"^\s*[\*\-]\s+", line):
            if not in_list: out.append("<ul>"); in_list = True
            out.append(f"<li>{html.escape(re.sub(r'^\\s*[\\*\\-]\\s+', '', line))}</li>")
        elif line.strip():
            if in_list: out.append("</ul>"); in_list = False
            out.append(f"<p>{html.escape(line)}</p>")
    if in_list:
        out.append("</ul>")
    return "\n".join(out)


def build_standalone_html(md: str, theme: str = "executive-dark") -> str:
    meta, slides = split_marp_deck(md)
    palettes = {
        "executive-dark": ("#060b16", "#f8fafc", "#22d3ee"),
        "swiss-editorial": ("#f8fafc", "#0f172a", "#0284c7"),
        "terminal-mono": ("#050a07", "#d1fae5", "#10b981"),
        "investor-clean": ("#ffffff", "#111827", "#2563eb"),
    }
    bg, fg, acc = palettes.get(theme, palettes["executive-dark"])
    sec_html = "\n".join(f'<section class="slide">{_md_to_simple_html(s)}</section>' for s in slides)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"><title>Marp Deck | Code Scaffold</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: {bg}; color: {fg}; font-family: system-ui, -apple-system, sans-serif; }}
  .slide {{ width: 100vw; height: 100vh; padding: 8vh 8vw; display: none; flex-direction: column; justify-content: center; }}
  .slide.active {{ display: flex; }}
  h1 {{ font-size: clamp(32px, 5vw, 64px); margin: 0 0 0.4em; color: {acc}; }}
  h2 {{ font-size: clamp(24px, 3.6vw, 44px); margin: 0 0 0.4em; }}
  ul {{ font-size: clamp(18px, 2.2vw, 28px); line-height: 1.5; }}
  p {{ font-size: clamp(16px, 2vw, 24px); opacity: 0.9; }}
  .nav {{ position: fixed; right: 20px; bottom: 16px; font: 13px ui-monospace, monospace; opacity: 0.7; }}
</style>
</head>
<body>
{sec_html}
<div class="nav" id="nav"></div>
<script>
const slides = [...document.querySelectorAll('.slide')];
let i = 0;
function show(n) {{ i = Math.max(0, Math.min(slides.length - 1, n)); slides.forEach((s, idx) => s.classList.toggle('active', idx === i)); document.getElementById('nav').textContent = (i + 1) + ' / ' + slides.length + ' (Arrow keys)'; }}
addEventListener('keydown', (e) => {{ if (e.key === 'ArrowRight' || e.key === ' ') show(i + 1); if (e.key === 'ArrowLeft') show(i - 1); }});
show(0);
</script>
</body></html>"""


def run_self_test() -> int:
    print("[marp_lint] Running self-tests...")
    bad = "---\ntitle: No Marp\n---\n# Slide 1\n" + " ".join(["word"] * 110) + "\n![missing](nope.png)\n"
    res = lint_deck(bad, pathlib.Path("."))
    rules = {f["rule"] for f in res["findings"]}
    for r in ("missing-marp-directive", "slide-overflow-risk", "broken-image-link", "no-speaker-notes"):
        assert r in rules, f"Missing expected rule {r} in {rules}"
    print(f"  [OK] Caught all 4 deck issues: {sorted(rules)}")

    good = "---\nmarp: true\ntheme: default\n---\n\n# Clean Deck\n\n* Point one\n* Point two\n\n<!-- Speaker note -->\n\n---\n\n## Slide Two\n\n* Crisp summary\n"
    g_res = lint_deck(good)
    assert g_res["passed"] and g_res["slide_count"] == 2 and g_res["warn"] == 0
    html_out = build_standalone_html(good, "executive-dark")
    assert "Clean Deck" in html_out and "Slide Two" in html_out
    print("  [OK] Clean deck passed lint and exported standalone HTML")
    print("[marp_lint] ALL SELF-TESTS PASSED.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Code Scaffold Marp Slide Overflow Linter & HTML Exporter")
    parser.add_argument("deck", nargs="?", type=pathlib.Path, help="Path to Markdown Marp deck")
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    parser.add_argument("--build-html", type=pathlib.Path, default=None, help="Export standalone themed HTML deck")
    parser.add_argument("--theme", default="executive-dark", help="Theme preset for HTML export")
    parser.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = parser.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.deck:
        parser.print_help()
        return 1
    md = args.deck.read_text(encoding="utf-8")
    if args.build_html:
        args.build_html.write_text(build_standalone_html(md, args.theme), encoding="utf-8")
        print(f"Wrote standalone HTML deck to {args.build_html}")
        return 0
    res = lint_deck(md, args.deck.parent)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(f"Slides: {res['slide_count']} | Notes: {res['notes_coverage_pct']}% | CRITICAL: {res['critical']} | WARN: {res['warn']}")
        for f in res["findings"]:
            print(f"  [{f['severity']}] {f['rule']} (slide {f['slide']}): {f['message']}")
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
