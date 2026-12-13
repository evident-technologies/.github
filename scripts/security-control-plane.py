#!/usr/bin/env python3
"""Read-only security registry validation and GitHub repository inventory."""
from __future__ import annotations
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "governance/security-control-plane.json"

def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def validate(registry):
    errors = []
    if registry.get("schema_version") != 1:
        errors.append("unsupported schema_version")
    authority = registry.get("authority", {})
    if authority.get("runner_identity_and_admission") != "evident-technologies/evident-runtime":
        errors.append("runner admission authority must remain Evident Runtime")
    if authority.get("this_registry_grants_execution") is not False:
        errors.append("this registry must not grant execution")
    defaults = registry.get("defaults", {})
    for key, expected in {
        "new_repository": "portable",
        "unlisted_repository": "portable",
        "fork_or_external_pull_request": "portable-no-secrets",
        "unknown_identity": "deny-private-runner",
        "private_evidence": "never-on-actions-runners",
    }.items():
        if defaults.get(key) != expected:
            errors.append(f"unsafe default: {key}")
    for project in registry.get("account_scope", {}).get("client_projects", []):
        if not project.get("repository") or project.get("authorization_status") != "approved" or not project.get("authorization_reference"):
            errors.append("every client project requires an exact repository, approved status, and authorization reference")
    for name, pool in registry.get("runner_classes", {}).items():
        if name != "portable" and not pool.get("admission_source"):
            errors.append(f"privileged pool lacks an admission source: {name}")
    invariants = set(registry.get("security_invariants", []))
    required = {
        "Fork and external pull-request code never executes on private runners or receives secrets.",
        "Actions runners never process private evidence, legal source files, personal correspondence, or the private evidence vault.",
        "Reconciliation is report-first and never changes permissions, branch rules, runner groups, secrets, or Cloudflare resources.",
        "Runner groups and registrations are owner-scoped; no pool is presumed to serve another organization or a personal account."
    }
    if not required.issubset(invariants):
        errors.append("one or more mandatory security invariants are missing")
    return errors

def gh_json(endpoint):
    result = subprocess.run(
        ["gh", "api", "--paginate", "--slurp", endpoint],
        check=True, text=True, capture_output=True
    )
    pages = json.loads(result.stdout or "[]")
    return [item for page in pages for item in (page if isinstance(page, list) else [])]

def inventory(registry):
    scopes = registry["account_scope"]
    owners = set(scopes["observed_owner_namespaces"])
    user = scopes["primary_user"]
    repos = gh_json("/user/repos?per_page=100&affiliation=owner,collaborator,organization_member")
    rows = {}
    for repo in repos:
        owner = (repo.get("owner") or {}).get("login", "")
        full = repo.get("full_name", "")
        if not full:
            continue
        permissions = repo.get("permissions") or {}
        managed = owner == user or owner in owners
        rows[full] = {
            "repository": full,
            "owner": owner,
            "visibility": repo.get("visibility") or ("private" if repo.get("private") else "public"),
            "archived": bool(repo.get("archived")),
            "scope": "observed-owner-namespace" if managed else "collaboration",
            "permission": "admin" if permissions.get("admin") else "maintain" if permissions.get("maintain") else "write" if permissions.get("push") else "read",
            "runner_policy": "portable-until-runtime-admission-is-verified",
            "default_branch": repo.get("default_branch"),
        }
    return sorted(rows.values(), key=lambda row: row["repository"].lower())

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["validate", "inventory"])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        registry = load_json(REGISTRY)
        errors = validate(registry)
        if errors:
            print("\n".join("ERROR: " + item for item in errors), file=sys.stderr)
            return 1
        if args.command == "validate":
            print("Security control-plane registry: valid")
            return 0
        rows = inventory(registry)
        report = {
            "schema_version": 1,
            "mode": "read-only",
            "repositories_visible_to_authenticated_user": len(rows),
            "managed_owner_scope": sum(r["scope"] == "observed-owner-namespace" for r in rows),
            "collaborations": sum(r["scope"] == "collaboration" for r in rows),
            "repositories": rows,
            "limitations": [
                "GitHub API visibility is not proof of organization ownership or administrator authority.",
                "Private runner admission must be cross-checked against Evident Runtime and provider runner-group access.",
                "This command never changes GitHub, runner, credential, or Cloudflare settings."
            ]
        }
        rendered = json.dumps(report, indent=2) + "\n"
        if args.output:
            args.output.write_text(rendered, encoding="utf-8")
        else:
            print(rendered, end="")
        return 0
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
