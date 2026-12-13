#!/usr/bin/env python3
"""Terraform external-data guard: read repository, branch protection and rulesets; never mutate."""
import json
import re
import subprocess
import sys
from urllib.parse import quote

def gh(endpoint):
    process = subprocess.run(["gh", "api", endpoint], capture_output=True, text=True)
    if process.returncode == 0:
        try:
            return "ok", json.loads(process.stdout)
        except json.JSONDecodeError:
            return "unknown", None
    message = (process.stderr + process.stdout).strip()
    if re.search(r"HTTP 404|status.?404|Not Found", message, re.I):
        return "not-found", None
    return "unknown", None

def main():
    try:
        query = json.load(sys.stdin)
        repository = query["repository"]
        branch = query.get("branch", "")
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
            raise ValueError("Invalid owner/repository.")
        state, metadata = gh(f"repos/{repository}")
        if state != "ok" or not isinstance(metadata, dict):
            raise RuntimeError("Repository metadata unreadable; fail closed.")
        branch = branch or metadata.get("default_branch")
        if not branch:
            raise RuntimeError("Default branch unknown; fail closed.")
        branch_state, _ = gh(f"repos/{repository}/branches/{quote(branch, safe='')}")
        if branch_state != "ok":
            raise RuntimeError("Default branch could not be verified; fail closed.")
        protection_state, _ = gh(f"repos/{repository}/branches/{quote(branch, safe='')}/protection")
        protection = "empty" if protection_state == "not-found" else "present" if protection_state == "ok" else "unknown"
        ruleset_state, rulesets = gh(f"repos/{repository}/rulesets?includes_parents=false&per_page=100")
        if ruleset_state != "ok" or not isinstance(rulesets, list):
            rules = "unknown"
        else:
            rules = "empty" if not rulesets else "present"
        if protection == "unknown" or rules == "unknown":
            raise RuntimeError("Protection/ruleset state unreadable; fail closed.")
        owner_type = (metadata.get("owner") or {}).get("type", "unknown")
        result = {
            "repository": repository,
            "owner_type": str(owner_type),
            "visibility": str(metadata.get("visibility", "unknown")),
            "archived": str(bool(metadata.get("archived"))).lower(),
            "default_branch": str(branch),
            "protection_state": protection,
            "ruleset_state": rules,
            "repository_id": str(metadata.get("id", "")),
        }
        print(json.dumps(result, sort_keys=True))
    except Exception as exc:
        print(f"repository guard failed: {exc}", file=sys.stderr)
        raise SystemExit(1)

if __name__ == "__main__":
    main()
