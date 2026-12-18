#!/usr/bin/env python3
"""Read-only reconciliation of repository visibility, Runtime admission and protection state."""
from __future__ import annotations
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))

def run_gh(endpoint: str):
    proc = subprocess.run(["gh", "api", endpoint], text=True, capture_output=True)
    if proc.returncode == 0:
        try:
            return "ok", json.loads(proc.stdout)
        except json.JSONDecodeError:
            return "unknown", None
    error = (proc.stderr + proc.stdout).strip()
    if re.search(r"HTTP 404|status.?404|Not Found", error, re.I):
        return "not-found", None
    return "unknown", None

def probe_repository(repo: str, default_branch: str):
    metadata_state, metadata = run_gh(f"repos/{repo}")
    if metadata_state != "ok" or not isinstance(metadata, dict):
        return {"metadata_state": "unknown", "protection_state": "unknown", "ruleset_state": "unknown"}
    branch = quote(default_branch, safe="")
    branch_state, _ = run_gh(f"repos/{repo}/branches/{branch}")
    if branch_state != "ok":
        protection_state = "unknown"
    else:
        protection_state, _ = run_gh(f"repos/{repo}/branches/{branch}/protection")
    if protection_state == "not-found":
        protection_state = "empty"
    elif protection_state == "ok":
        protection_state = "present"
    else:
        protection_state = "unknown"
    ruleset_state, rulesets = run_gh(f"repos/{repo}/rulesets?includes_parents=false&per_page=100")
    if ruleset_state == "ok" and isinstance(rulesets, list):
        ruleset_state = "empty" if len(rulesets) == 0 else "present"
    else:
        ruleset_state = "unknown"
    return {
        "metadata_state": "ok",
        "live_visibility": metadata.get("visibility", "unknown"),
        "live_archived": bool(metadata.get("archived")),
        "live_default_branch": metadata.get("default_branch"),
        "live_repository_id": str(metadata.get("id", "")),
        "protection_state": protection_state,
        "ruleset_state": ruleset_state,
    }

def classify(row, admission, owner_plans, live):
    repo = row["repository"]
    plan = owner_plans.get(row["owner"], "unknown")
    runtime = admission.get(repo)
    result = {
        **row,
        "owner_plan": plan,
        "runtime_state": runtime.get("state", "not-admitted") if runtime else "not-admitted",
        "default_pool": runtime.get("default_pool") if runtime else "portable",
        "allowed_pools": runtime.get("allowed_pools", ["portable"]) if runtime else ["portable"],
        "runtime_production_mutation": bool(runtime.get("production_mutation", False)) if runtime else False,
        "runtime_production_mutation_scope": runtime.get("production_mutation_scope", []) if runtime else [],
        "runtime_placement_exception_count": len(runtime.get("placement_exceptions", [])) if runtime else 0,
        "runner_admission_class": (
            "active-with-privileged-pools" if runtime and any(pool != "portable" for pool in runtime.get("allowed_pools", []))
            else "active-portable-only" if runtime and runtime.get("state") == "active"
            else "archived" if runtime and runtime.get("state") == "archived"
            else "not-admitted"
        ),
        "existing_protection_state": row.get("existing_protection_state", "not-probed"),
        "existing_ruleset_state": "not-probed",
        "live_metadata_state": "not-probed",
        "ruleset_decision": "skip",
        "guardrail": "manual-audit",
        "reason": "",
    }
    if live:
        probe = probe_repository(repo, row.get("default_branch") or "main")
        result.update({
            "existing_protection_state": probe["protection_state"],
            "existing_ruleset_state": probe["ruleset_state"],
            "live_metadata_state": probe["metadata_state"],
        })
        if probe["metadata_state"] == "ok":
            drift = (
                probe.get("live_visibility") != row.get("visibility")
                or probe.get("live_archived") != row.get("archived")
                or probe.get("live_default_branch") != row.get("default_branch")
                or (row.get("repository_id") and probe.get("live_repository_id") != row.get("repository_id"))
            )
            if drift:
                result["live_metadata_state"] = "drift"
    if row.get("archived"):
        result.update(ruleset_decision="skip", guardrail="archived", reason="Archived repository; no new enforcement.")
    elif row["visibility"] == "private":
        result.update(
            guardrail="private-free-ci-only" if plan == "free" else "private-plan-review",
            reason="Private repository is not eligible for repository rulesets on GitHub Free; use local hooks and reusable CI checks."
        )
    elif result["live_metadata_state"] == "drift":
        result["reason"] = "Visibility snapshot differs from live repository metadata; refresh and review."
    elif result["live_metadata_state"] == "unknown":
        result["reason"] = "Live repository metadata could not be verified."
    elif plan != "free":
        result["reason"] = "Owner plan is not verified as Free; no plan-dependent ruleset action."
    elif not live:
        result["reason"] = "Protection and ruleset state have not been probed; live read-only verification required."
    elif result["existing_protection_state"] == "unknown" or result["existing_ruleset_state"] == "unknown":
        result["reason"] = "Protection or ruleset state is unreadable; fail closed and do not mutate."
    elif result["existing_protection_state"] == "present" or result["existing_ruleset_state"] == "present":
        result.update(guardrail="manual-existing-policy", reason="Existing branch protection or ruleset detected; do not overwrite or duplicate.")
    elif not runtime or runtime.get("state") != "active":
        result.update(guardrail="public-ci-review", reason="No active Runtime admission record; portable CI remains the default.")
    else:
        result.update(
            ruleset_decision="eligible",
            guardrail="free-public-ruleset-candidate",
            reason="Public, active, owner plan verified Free, live metadata matches, and existing branch protection/rulesets are verified empty."
        )
    return result

def build_report(snapshot, runtime_doc, live=False):
    if snapshot.get("repository_count") != len(snapshot.get("repositories", [])):
        raise ValueError("Visibility snapshot repository_count does not match its repository rows.")
    admission_rows = runtime_doc.get("repositories")
    if not isinstance(admission_rows, list):
        raise ValueError("Runtime admission document must contain a repositories array.")
    admission = {}
    for item in admission_rows:
        repo = item.get("repo")
        if not repo or repo in admission:
            raise ValueError("Runtime admission contains a missing or duplicate repository key.")
        admission[repo] = item
    plans = snapshot.get("owner_plan_assumptions", {})
    rows = [classify(row, admission, plans, live) for row in snapshot["repositories"]]
    rows.sort(key=lambda item: item["repository"])
    visible = {row["repository"] for row in snapshot["repositories"]}
    runtime_only = sorted(set(admission) - visible)
    return {
        "schema_version": 1,
        "mode": "live-read-only" if live else "snapshot-only-no-protection-probe",
        "visibility_snapshot_observed_on": snapshot.get("observed_on"),
        "visibility_snapshot_count": len(rows),
        "runtime_admission_source": runtime_doc.get("observed_org_inventory", "caller-supplied Runtime admission document"),
        "summary": {
            "free_public_ruleset_candidates": sum(r["ruleset_decision"] == "eligible" for r in rows),
            "private_free_ci_only": sum(r["guardrail"] == "private-free-ci-only" for r in rows),
            "archived": sum(r["guardrail"] == "archived" for r in rows),
            "manual_audit_or_review": sum(r["guardrail"] in {"manual-audit", "private-plan-review", "public-ci-review", "manual-existing-policy"} for r in rows),
            "unknown_protection": sum(r["existing_protection_state"] in {"unknown", "not-probed"} for r in rows),
            "not_admitted_to_runtime": sum(r["runtime_state"] != "active" for r in rows),
            "runtime_repositories_missing_from_visibility_snapshot": len(runtime_only),
        },
        "runtime_only_repositories": runtime_only,
        "repositories": rows,
        "mutation_performed": False,
    }

def markdown(report):
    lines = [
        "# Repository Security Compliance Matrix", "",
        f"- Mode: `{report['mode']}`",
        f"- Visibility snapshot date: `{report['visibility_snapshot_observed_on']}`",
        f"- Repositories: **{report['visibility_snapshot_count']}**",
        f"- Free public ruleset candidates: **{report['summary']['free_public_ruleset_candidates']}**",
        f"- Private Free CI-only: **{report['summary']['private_free_ci_only']}**",
        f"- Archived: **{report['summary']['archived']}**",
        f"- Unknown/unprobed protection: **{report['summary']['unknown_protection']}**",
        "", "| Repository | Visibility | Archived | Runtime | Protection | Rulesets | Decision | Reason |",
        "|---|---|---:|---|---|---|---|---|",
    ]
    for r in report["repositories"]:
        reason = r["reason"].replace("|", "\\|")
        lines.append(f"| `{r['repository']}` | {r['visibility']} | {str(r['archived']).lower()} | {r['runtime_state']} | {r['existing_protection_state']} | {r['existing_ruleset_state']} | {r['guardrail']} | {reason} |")
    if report["runtime_only_repositories"]:
        lines.extend(["", "## Runtime entries missing from visibility snapshot", ""])
        lines.extend(f"- `{repo}`" for repo in report["runtime_only_repositories"])
    lines.extend(["", "No GitHub or Cloudflare resources were changed by this report.", ""])
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--visibility-snapshot", type=Path, required=True)
    parser.add_argument("--runtime-admission", type=Path, required=True)
    parser.add_argument("--live", action="store_true", help="Read GitHub repository/protection/ruleset state using gh; never writes.")
    parser.add_argument("--json-out", type=Path, required=True)
    parser.add_argument("--markdown-out", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = build_report(read_json(args.visibility_snapshot), read_json(args.runtime_admission), args.live)
        args.json_out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        args.markdown_out.write_text(markdown(report), encoding="utf-8")
        print(json.dumps(report["summary"], sort_keys=True))
        return 0
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
