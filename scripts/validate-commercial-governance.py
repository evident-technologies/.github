#!/usr/bin/env python3
"""Validate private commercial registers and public marketing asset manifests."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
POLICY = ROOT / "governance" / "commercial-governance.json"


class ValidationError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValidationError(message)


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ValidationError(f"Cannot read valid JSON from {path}: {error.__class__.__name__}") from error
    require(isinstance(value, dict), f"{path} must contain a JSON object")
    return value


def validate_repository_register(path: Path) -> dict[str, Any]:
    policy = load_json(POLICY)
    data = load_json(path)
    require(data.get("schema") == "evident.commercial-repository-register/1", "Unexpected register schema")
    require(isinstance(data.get("register_id"), str) and data["register_id"].strip(), "Missing register ID")
    source = data.get("source")
    require(isinstance(source, dict), "Missing provider source")
    require(source.get("provider") == "github.com", "Unsupported repository provider")
    require(isinstance(source.get("actor_id"), int) and source["actor_id"] > 0, "Missing provider actor ID")
    owners = source.get("owners")
    require(isinstance(owners, list) and owners and len(set(owners)) == len(owners), "Invalid owner scope")
    repositories = data.get("repositories")
    require(isinstance(repositories, list), "Missing repositories")
    allowed_classes = set(policy["repository_classes"])
    allowed_maturity = set(policy["maturity_classes"])
    seen_ids: set[int] = set()
    seen_names: set[str] = set()
    for index, row in enumerate(repositories):
        label = f"repository[{index}]"
        require(isinstance(row, dict), f"{label} must be an object")
        repository_id = row.get("repository_id")
        full_name = row.get("full_name")
        require(isinstance(repository_id, int) and repository_id > 0 and repository_id not in seen_ids, f"{label} has invalid or duplicate repository ID")
        require(isinstance(full_name, str) and full_name.count("/") == 1 and full_name not in seen_names, f"{label} has invalid or duplicate full name")
        require(full_name.split("/", 1)[0] in owners, f"{label} is outside source owner scope")
        seen_ids.add(repository_id)
        seen_names.add(full_name)
        require(isinstance(row.get("node_id"), str) and row["node_id"], f"{label} has no node ID")
        require(row.get("visibility") in {"public", "private", "internal"}, f"{label} has invalid visibility")
        require(isinstance(row.get("default_branch"), str) and row["default_branch"], f"{label} has no default branch")
        sha = row.get("default_branch_sha")
        require(sha is None or isinstance(sha, str) and len(sha) == 40 and all(c in "0123456789abcdef" for c in sha), f"{label} has invalid default branch SHA")
        classes = row.get("classes")
        require(isinstance(classes, list) and classes and len(classes) == len(set(classes)) and set(classes) <= allowed_classes, f"{label} has invalid commercial classes")
        require(row.get("maturity") in allowed_maturity, f"{label} has invalid maturity")
        for key in ("business_purpose", "responsible_owner", "maintenance_obligation", "next_objective"):
            require(isinstance(row.get(key), str) and row[key].strip(), f"{label} is missing {key}")
        evidence = row.get("classification_evidence")
        require(isinstance(evidence, list) and evidence and all(isinstance(item, str) and item.strip() for item in evidence), f"{label} lacks classification evidence")
        require(row.get("confidence") in {"low", "medium", "high"}, f"{label} has invalid confidence")
        economics = row.get("economic_contribution")
        require(isinstance(economics, dict), f"{label} lacks economic contribution")
        require(economics.get("status") in {"verified", "estimated", "unknown"}, f"{label} has invalid economic status")
        require(economics.get("currency") == "USD", f"{label} must declare USD currency")
        require(isinstance(economics.get("evidence"), str) and economics["evidence"].strip(), f"{label} lacks economic evidence")
        if economics["status"] == "unknown":
            require(not any(key in economics for key in ("revenue", "direct_cost", "labor_hours", "recurring_cost", "contribution")), f"{label} invents amounts despite unknown economics")
        if row.get("publication_hold") is True:
            require(row["visibility"] != "public" or row["maturity"] not in {"commercially-available"}, f"{label} publication hold conflicts with public availability")
    return {
        "status": "PASS",
        "kind": "repository-register",
        "repositories": len(repositories),
        "owners": len(owners),
        "unknown_economics": sum(row["economic_contribution"]["status"] == "unknown" for row in repositories),
        "publication_holds": sum(row.get("publication_hold") is True for row in repositories),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def validate_asset_manifest(path: Path) -> dict[str, Any]:
    policy = load_json(POLICY)
    data = load_json(path)
    require(data.get("schema") == "evident.marketing-asset-manifest/1", "Unexpected asset manifest schema")
    require(isinstance(data.get("manifest_id"), str) and data["manifest_id"], "Missing manifest ID")
    assets = data.get("assets")
    require(isinstance(assets, list), "Missing assets")
    allowed_approval = set(policy["asset_statuses"])
    allowed_rights = set(policy["rights_statuses"])
    seen: set[str] = set()
    for index, asset in enumerate(assets):
        label = f"asset[{index}]"
        require(isinstance(asset, dict), f"{label} must be an object")
        asset_id = asset.get("asset_id")
        require(isinstance(asset_id, str) and asset_id and asset_id not in seen, f"{label} has invalid or duplicate ID")
        seen.add(asset_id)
        require(asset.get("project_class") in {"paid-client", "private-concept", "company-demonstration", "licensed-material", "public-interest"}, f"{label} has invalid project class")
        require(asset.get("approval_status") in allowed_approval, f"{label} has invalid approval status")
        require(asset.get("rights_status") in allowed_rights, f"{label} has invalid rights status")
        require(asset.get("classification") in {"public", "private"}, f"{label} has invalid classification")
        if asset.get("classification") == "public":
            require(asset.get("approval_status") in {"approved", "published"}, f"{label} is not approved for public use")
            require(asset.get("rights_status") not in {"review-required", "do-not-publish", "unknown"}, f"{label} lacks public rights clearance")
        variants = asset.get("variants")
        require(isinstance(variants, list) and variants, f"{label} has no variants")
        for variant in variants:
            require(isinstance(variant, dict), f"{label} variant must be an object")
            digest = variant.get("sha256")
            require(isinstance(digest, str) and len(digest) == 64 and all(c in "0123456789abcdef" for c in digest), f"{label} has invalid variant digest")
        require(isinstance(asset.get("digest"), str) and len(asset["digest"]) == 64, f"{label} has invalid record digest")
    return {
        "status": "PASS",
        "kind": "asset-manifest",
        "assets": len(assets),
        "approved": sum(asset["approval_status"] in {"approved", "published"} for asset in assets),
        "blocked": sum(asset["approval_status"] == "blocked" for asset in assets),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=("repository-register", "asset-manifest"))
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    try:
        result = validate_repository_register(args.path) if args.kind == "repository-register" else validate_asset_manifest(args.path)
    except ValidationError as error:
        print(json.dumps({"status": "FAIL", "error": str(error)}, indent=2, sort_keys=True))
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
