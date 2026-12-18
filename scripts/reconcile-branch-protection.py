#!/usr/bin/env python3
"""Read or create a narrow public-repository branch protection baseline; never overwrite."""
import argparse
import json
import re
import subprocess
import sys
from urllib.parse import quote

def gh(args, payload=None):
    command = ["gh", "api", *args]
    if payload is not None:
        command += ["--input", "-"]
    return subprocess.run(
        command,
        input=json.dumps(payload) if payload is not None else None,
        text=True,
        capture_output=True,
    )

def is_http_404(result):
    return bool(re.search(r"HTTP 404|status.?404", result.stderr + result.stdout, re.I))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", required=True, help="Exact owner/repository")
    parser.add_argument("--branch", required=True, help="Exact existing branch")
    parser.add_argument("--owner-plan", default="unknown", choices=["free", "pro", "team", "enterprise", "unknown"])
    parser.add_argument("--authorization-reference", default="", help="Approval/ticket reference for this exact mutation")
    parser.add_argument("--apply", action="store_true", help="Apply only to a verified public Free-plan repository")
    args = parser.parse_args()

    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", args.repository):
        parser.error("--repository must be an exact owner/repository")
    if not args.branch or args.branch.startswith("-"):
        parser.error("--branch must be an exact branch name")

    metadata = gh([f"repos/{args.repository}"])
    if metadata.returncode:
        print("Repository metadata unreadable; refusing mutation.", file=sys.stderr)
        return 2
    try:
        repo = json.loads(metadata.stdout)
    except ValueError:
        print("Repository metadata malformed; refusing mutation.", file=sys.stderr)
        return 2

    if repo.get("archived") is True:
        print("Archived repository; no protection mutation.")
        return 0
    if repo.get("visibility") != "public":
        print("Private repository: GitHub Free policy is local hooks + reusable CI + audit skip. No ruleset or branch-protection mutation.")
        return 0
    if args.owner_plan != "free":
        print("Owner plan is not explicitly verified as Free; no mutation.")
        return 0

    branch_path = quote(args.branch, safe="")
    branch_check = gh([f"repos/{args.repository}/branches/{branch_path}"])
    if branch_check.returncode:
        print("Branch existence unreadable or branch missing; refusing mutation.", file=sys.stderr)
        return 2

    rulesets = gh([f"repos/{args.repository}/rulesets?includes_parents=false&per_page=100"])
    if rulesets.returncode:
        print("Repository ruleset state unknown or unreadable; refusing mutation.", file=sys.stderr)
        return 2
    try:
        existing_rulesets = json.loads(rulesets.stdout)
    except ValueError:
        print("Repository ruleset response malformed; refusing mutation.", file=sys.stderr)
        return 2
    if not isinstance(existing_rulesets, list):
        print("Repository ruleset response has an unexpected shape; refusing mutation.", file=sys.stderr)
        return 2
    if existing_rulesets:
        print("Existing repository ruleset detected; refusing to add overlapping branch protection.")
        return 0

    protection_endpoint = f"repos/{args.repository}/branches/{branch_path}/protection"
    protection = gh([protection_endpoint])
    if protection.returncode == 0:
        print("Existing branch protection detected; refusing to overwrite, import implicitly or weaken it.")
        print(protection.stdout)
        return 0
    if not is_http_404(protection):
        print("Protection state unknown or unreadable; refusing mutation.", file=sys.stderr)
        print(protection.stderr.strip(), file=sys.stderr)
        return 2

    payload = {
        "required_status_checks": None,
        "enforce_admins": True,
        "required_pull_request_reviews": {
            "dismiss_stale_reviews": True,
            "require_code_owner_reviews": False,
            "required_approving_review_count": 0,
        },
        "restrictions": None,
        "required_linear_history": True,
        "allow_force_pushes": False,
        "allow_deletions": False,
    }

    if not args.apply:
        print("Read-only mode. Protection is verified absent on an existing public branch.")
        print(json.dumps(payload, indent=2))
        return 0

    if not args.authorization_reference.strip():
        print("--apply requires --authorization-reference; refusing an undocumented change.", file=sys.stderr)
        return 2
    permissions = repo.get("permissions") or {}
    if permissions.get("admin") is not True:
        print("Authenticated identity is not confirmed as repository admin; refusing mutation.", file=sys.stderr)
        return 2

    print(f"Applying branch protection to {args.repository}:{args.branch}. Approval: {args.authorization_reference}")
    result = gh(["--method", "PUT", protection_endpoint], payload)
    if result.returncode:
        print(result.stderr, file=sys.stderr)
        print("No successful protection change was confirmed.", file=sys.stderr)
        return 2
    print(result.stdout)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
