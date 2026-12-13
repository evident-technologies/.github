import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("control_plane", ROOT / "scripts/security-control-plane.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

def test_registry_is_valid():
    registry = module.load_json(ROOT / "governance/security-control-plane.json")
    assert module.validate(registry) == []

def test_public_visibility_snapshot_contains_aggregate_counts_only():
    snapshot = module.load_json(ROOT / "inventory/visibility-snapshot-2026-12-12.json")
    assert snapshot["repository_count"] == 55
    assert snapshot["visibility_counts"] == {"public": 6, "private": 49}
    assert snapshot["archived_count"] == 5
    assert snapshot["repository_names_redacted"] is True
    assert "repositories" not in snapshot

def test_public_summary_does_not_publish_per_owner_plan_data():
    snapshot = module.load_json(ROOT / "inventory/visibility-snapshot-2026-12-12.json")
    assert snapshot["owner_plan_assumptions"]["evident-technologies"] == "free"
    assert snapshot["owner_plan_assumptions"]["other-owner-scopes"] == "unknown"

def test_cloudflare_modules_are_disabled_and_protected():
    zone = (ROOT / "cloudflare/zone-baseline/main.tf").read_text()
    waf = (ROOT / "cloudflare/waf-custom/main.tf").read_text()
    variables = (ROOT / "cloudflare/zone-baseline/variables.tf").read_text()
    waf_variables = (ROOT / "cloudflare/waf-custom/variables.tf").read_text()
    assert 'default     = false' in variables
    assert 'default     = false' in waf_variables
    assert zone.count("prevent_destroy = true") == 1
    assert waf.count("prevent_destroy = true") == 1
    assert 'ssl              = "strict"' in zone
    assert 'always_use_https = "on"' in zone
    assert 'min_tls_version  = var.minimum_tls_version' in zone

def test_cloudflare_scope_excludes_dns_access_hsts_workers_pages():
    for path in [ROOT / "cloudflare/zone-baseline/main.tf", ROOT / "cloudflare/waf-custom/main.tf"]:
        source = path.read_text()
        for forbidden in ["cloudflare_record", "cloudflare_zero_trust_access", "cloudflare_worker", "cloudflare_pages", "cloudflare_page_rule"]:
            assert forbidden not in source

def test_repository_ruleset_is_public_only_and_opt_in():
    variables = (ROOT / "terraform/github-public-repository-ruleset/variables.tf").read_text()
    main = (ROOT / "terraform/github-public-repository-ruleset/main.tf").read_text()
    assert 'default     = false' in variables
    assert 'var.owner_plan == "free"' in main
    assert 'local.guard.owner_type == "Organization"' in main
    assert 'local.guard.visibility == "public"' in main
    assert 'local.guard.protection_state == "empty"' in main
    assert 'local.guard.ruleset_state == "empty"' in main
    assert "prevent_destroy = true" in main
    assert "pull_request {" in main
    assert "required_approving_review_count = 0" in main

def test_branch_protection_fallback_is_public_free_only_and_fail_closed():
    source = (ROOT / "scripts/reconcile-branch-protection.py").read_text()
    assert 'repo.get("visibility") != "public"' in source
    assert 'args.owner_plan != "free"' in source
    assert "Protection state unknown or unreadable" in source or "Protection state unknown" in source
    assert "Repository ruleset state unknown or unreadable" in source
    assert "Existing branch protection detected; refusing to overwrite" in source

def test_no_organization_ruleset_module_remains():
    assert not (ROOT / "terraform/github-rulesets").exists()

def test_cloudflare_deployment_workflows_default_disabled():
    for path in [ROOT / ".github/workflows/cloudflare-pages.yml", ROOT / ".github/workflows/cloudflare-workers.yml"]:
        source = path.read_text()
        assert "default: false" in source
        assert "github.event_name == 'push'" in source
        assert "github.ref_protected" in source
