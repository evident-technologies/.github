import importlib.util

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("reconcile_visibility", ROOT / "scripts/reconcile_visibility.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

def fixture():
    snapshot = {
        "observed_on": "2026-12-12",
        "repository_count": 4,
        "owner_plan_assumptions": {"evident-technologies": "free"},
        "repositories": [
            {"repository":"evident-technologies/pub","owner":"evident-technologies","visibility":"public","archived":False,"default_branch":"main","repository_id":"1","existing_protection_state":"not-probed"},
            {"repository":"evident-technologies/priv","owner":"evident-technologies","visibility":"private","archived":False,"default_branch":"main","repository_id":"2","existing_protection_state":"not-probed"},
            {"repository":"evident-technologies/old","owner":"evident-technologies","visibility":"private","archived":True,"default_branch":"main","repository_id":"3","existing_protection_state":"not-probed"},
            {"repository":"client/unknown","owner":"client","visibility":"public","archived":False,"default_branch":"main","repository_id":"4","existing_protection_state":"not-probed"}
        ]
    }
    runtime = {"repositories":[{"repo":"evident-technologies/pub","state":"active","default_pool":"portable","allowed_pools":["portable"]},{"repo":"evident-technologies/priv","state":"active","default_pool":"portable","allowed_pools":["portable"]}]}
    return snapshot, runtime

def test_snapshot_only_never_claims_eligibility():
    snapshot, runtime = fixture()
    report = module.build_report(snapshot, runtime, live=False)
    assert report["summary"]["free_public_ruleset_candidates"] == 0
    assert report["repositories"][0]["existing_protection_state"] == "not-probed"

def test_private_free_repository_is_ci_only():
    snapshot, runtime = fixture()
    report = module.build_report(snapshot, runtime, live=False)
    row = next(r for r in report["repositories"] if r["repository"].endswith("/priv"))
    assert row["guardrail"] == "private-free-ci-only"
    assert row["ruleset_decision"] == "skip"

def test_archived_repository_is_skipped():
    snapshot, runtime = fixture()
    report = module.build_report(snapshot, runtime, live=False)
    row = next(r for r in report["repositories"] if r["repository"].endswith("/old"))
    assert row["guardrail"] == "archived"

def test_unknown_owner_plan_is_not_assumed_free():
    snapshot, runtime = fixture()
    report = module.build_report(snapshot, runtime, live=False)
    row = next(r for r in report["repositories"] if r["repository"] == "client/unknown")
    assert row["owner_plan"] == "unknown"
    assert row["guardrail"] == "manual-audit"

def test_existing_policy_is_never_eligible():
    snapshot, runtime = fixture()
    row = dict(snapshot["repositories"][0], existing_protection_state="present")
    result = module.classify(row, {"evident-technologies/pub": runtime["repositories"][0]}, snapshot["owner_plan_assumptions"], False)
    assert result["ruleset_decision"] == "skip"

def test_duplicate_runtime_entries_fail_closed():
    snapshot, runtime = fixture()
    runtime["repositories"].append(runtime["repositories"][0])
    try:
        module.build_report(snapshot, runtime)
    except ValueError:
        return
    raise AssertionError("duplicate Runtime admission entries must fail closed")
