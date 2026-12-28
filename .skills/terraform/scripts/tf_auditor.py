#!/usr/bin/env python3
"""
Terraform / OpenTofu HCL Security & Plan Blast-Radius Auditor (Code Scaffold)
Zero-dependency Python stdlib scanner for *.tf files and `terraform show -json` plan files.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
from typing import Any

SENSITIVE_PORTS = {22: "SSH", 3389: "RDP", 5432: "PostgreSQL", 3306: "MySQL", 6379: "Redis"}
STATEFUL_TYPES = {
    "aws_db_instance",
    "aws_rds_cluster",
    "aws_s3_bucket",
    "google_sql_database_instance",
    "google_storage_bucket",
    "azurerm_postgresql_flexible_server",
    "azurerm_storage_account",
}


def audit_hcl_text(hcl: str, source: str = "main.tf") -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    # Strip # and // comments
    clean = re.sub(r"(?m)^\s*(?:#|//).*$", "", hcl)

    # 1. Hardcoded AWS access keys
    if re.search(r"\bAKIA[0-9A-Z]{16}\b", clean):
        findings.append({
            "severity": "CRITICAL",
            "rule": "hardcoded-aws-key",
            "source": source,
            "message": "Hardcoded AWS access key (`AKIA...`) detected in HCL.",
            "fix": "Use OIDC workload identity or environment credentials outside `.tf` files.",
        })

    # 2. Hardcoded sensitive literal passwords
    if re.search(r"\b(password|secret_key|api_key)\s*=\s*\"(?!\$\{)[^\"]{6,}\"", clean, re.I):
        findings.append({
            "severity": "CRITICAL",
            "rule": "hardcoded-secret",
            "source": source,
            "message": "Hardcoded literal secret or password assignment detected.",
            "fix": "Reference an `ephemeral` value, `variable` (`sensitive = true`), or secrets manager data source.",
        })

    # 3. 0.0.0.0/0 ingress on sensitive ports
    for blk in re.finditer(r"ingress\s*\{[\s\S]*?\}", clean):
        txt = blk.group(0)
        if "0.0.0.0/0" in txt or "::/0" in txt:
            fp_m = re.search(r"from_port\s*=\s*(\d+)", txt)
            tp_m = re.search(r"to_port\s*=\s*(\d+)", txt)
            if fp_m and tp_m:
                fp, tp = int(fp_m.group(1)), int(tp_m.group(1))
                for port, label in SENSITIVE_PORTS.items():
                    if fp <= port <= tp:
                        findings.append({
                            "severity": "CRITICAL",
                            "rule": "open-sensitive-ingress",
                            "source": source,
                            "message": f"Ingress rule opens {label} (port {port}) to `0.0.0.0/0` or `::/0`.",
                            "fix": "Restrict CIDR blocks to bastion/VPN subnet or use SSM Session Manager.",
                        })

    # 4. Public bucket ACLs
    if re.search(r"acl\s*=\s*\"public-read(?:-write)?\"", clean, re.I) or '"allUsers"' in clean:
        findings.append({
            "severity": "CRITICAL",
            "rule": "public-storage-acl",
            "source": source,
            "message": "Public storage ACL (`public-read`/`allUsers`) detected.",
            "fix": "Enforce private bucket ACLs and public access blocks; serve via signed URLs or CDN.",
        })

    # 5. Disabled encryption
    if re.search(r"\b(storage_encrypted|encrypted)\s*=\s*false\b", clean, re.I):
        findings.append({
            "severity": "CRITICAL",
            "rule": "unencrypted-resource",
            "source": source,
            "message": "Explicitly disabled storage/database encryption (`= false`) detected.",
            "fix": "Set `encrypted = true` / `storage_encrypted = true` with a KMS key.",
        })

    # 6. Stateful resources without prevent_destroy
    for m in re.finditer(r'resource\s+"([^"]+)"\s+"([^"]+)"\s*\{', clean):
        rtype, rname = m.group(1), m.group(2)
        if rtype in STATEFUL_TYPES:
            # Scan approximate block slice
            start = m.end()
            depth = 1
            pos = start
            while pos < len(clean) and depth > 0:
                if clean[pos] == "{":
                    depth += 1
                elif clean[pos] == "}":
                    depth -= 1
                pos += 1
            body = clean[start:pos]
            if not re.search(r"prevent_destroy\s*=\s*true", body):
                findings.append({
                    "severity": "WARN",
                    "rule": "missing-prevent-destroy",
                    "source": source,
                    "message": f"Stateful resource `{rtype}.{rname}` lacks `lifecycle {{ prevent_destroy = true }}`.",
                    "fix": "Add `lifecycle { prevent_destroy = true }` to protect against accidental deletion.",
                })

    # 7. Missing required_version in terraform.tf/versions.tf
    if "terraform {" in clean and "required_version" not in clean:
        findings.append({
            "severity": "WARN",
            "rule": "missing-required-version",
            "source": source,
            "message": "Terraform block omits `required_version` constraint.",
            "fix": "Add `required_version = \">= 1.9.0\"` (or OpenTofu equivalent) for reproducible plans.",
        })
    return findings


def audit_plan_json(data: dict[str, Any]) -> dict[str, Any]:
    counts = {"create": 0, "update": 0, "replace": 0, "destroy": 0, "no_op": 0}
    blockers: list[dict[str, Any]] = []
    changes = []
    for rc in data.get("resource_changes", []):
        addr = rc.get("address", "")
        rtype = rc.get("type", "")
        actions = rc.get("change", {}).get("actions", [])
        if actions == ["create"]:
            kind = "create"
        elif actions == ["update"]:
            kind = "update"
        elif actions == ["delete"]:
            kind = "destroy"
        elif "create" in actions and "delete" in actions:
            kind = "replace"
        else:
            kind = "no_op"
        counts[kind] += 1
        changes.append({"address": addr, "type": rtype, "action": kind, "stateful": rtype in STATEFUL_TYPES})
        if kind in ("replace", "destroy") and rtype in STATEFUL_TYPES:
            blockers.append({
                "severity": "CRITICAL",
                "rule": f"stateful-{kind}",
                "source": addr,
                "message": f"Stateful resource `{addr}` is scheduled for **{kind.upper()}** (potential data loss).",
                "fix": "Verify snapshot backups, check `moved {}` blocks, and confirm explicitly before apply.",
            })
    return {"counts": counts, "changes": changes, "blockers": blockers, "safe_to_apply": len(blockers) == 0}


def audit_path(target: pathlib.Path, plan_path: pathlib.Path | None = None) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    files = [target] if target.is_file() else [p for p in target.rglob("*.tf") if ".terraform" not in p.parts]
    for f in files:
        findings.extend(audit_hcl_text(f.read_text(encoding="utf-8", errors="replace"), str(f)))
    out: dict[str, Any] = {
        "files_scanned": len(files),
        "critical": sum(1 for f in findings if f["severity"] == "CRITICAL"),
        "warn": sum(1 for f in findings if f["severity"] == "WARN"),
        "findings": findings,
        "plan": None,
    }
    if plan_path and plan_path.exists():
        plan_data = json.loads(plan_path.read_text(encoding="utf-8"))
        out["plan"] = audit_plan_json(plan_data)
        out["critical"] += len(out["plan"]["blockers"])
    out["passed"] = out["critical"] == 0
    return out


def run_self_test() -> int:
    print("[tf_auditor] Running self-tests...")
    bad_hcl = """
    terraform {}
    resource "aws_security_group" "web" {
      ingress { from_port = 22 to_port = 22 cidr_blocks = ["0.0.0.0/0"] }
    }
    resource "aws_s3_bucket" "data" { acl = "public-read" }
    resource "aws_db_instance" "prod" {
      storage_encrypted = false
      password = "supersecretpassword123"
    }
    """
    rules = {f["rule"] for f in audit_hcl_text(bad_hcl, "bad.tf")}
    for r in ("open-sensitive-ingress", "public-storage-acl", "unencrypted-resource", "hardcoded-secret", "missing-prevent-destroy", "missing-required-version"):
        assert r in rules, f"Missing expected rule {r} in {rules}"
    print(f"  [OK] Caught all 6 HCL issues: {sorted(rules)}")

    plan = {
        "resource_changes": [
            {"address": "aws_db_instance.prod", "type": "aws_db_instance", "change": {"actions": ["delete", "create"]}},
            {"address": "aws_instance.app", "type": "aws_instance", "change": {"actions": ["update"]}},
        ]
    }
    pr = audit_plan_json(plan)
    assert pr["counts"]["replace"] == 1 and not pr["safe_to_apply"]
    print("  [OK] Blast-radius caught stateful DB replace trap")
    print("[tf_auditor] ALL SELF-TESTS PASSED.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Code Scaffold Terraform/OpenTofu Security & Blast-Radius Auditor")
    parser.add_argument("path", nargs="?", type=pathlib.Path, default=pathlib.Path("."), help=".tf file or directory")
    parser.add_argument("--plan", type=pathlib.Path, default=None, help="Optional `terraform show -json plan.out` file")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parser.add_argument("--self-test", action="store_true", help="Run built-in verification suite")
    args = parser.parse_args()
    if args.self_test:
        return run_self_test()
    res = audit_path(args.path, args.plan)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(f"Scanned {res['files_scanned']} .tf file(s): {res['critical']} CRITICAL, {res['warn']} WARN")
        for f in res["findings"]:
            print(f"  [{f['severity']}] {f['rule']} ({f['source']}): {f['message']}")
        if res["plan"]:
            print(f"Plan blast radius: {res['plan']['counts']} | safe_to_apply={res['plan']['safe_to_apply']}")
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
