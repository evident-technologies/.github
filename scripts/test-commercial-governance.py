#!/usr/bin/env python3
import copy
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SPEC = importlib.util.spec_from_file_location("commercial", Path(__file__).with_name("validate-commercial-governance.py"))
commercial = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(commercial)


def repository():
    return {
        "schema": "evident.commercial-repository-register/1",
        "register_id": "fixture",
        "generated_at": "2026-12-17T00:00:00Z",
        "source": {"provider": "github.com", "actor_id": 1, "owners": ["owner"]},
        "repositories": [{
            "repository_id": 2,
            "node_id": "R_fixture",
            "full_name": "owner/site",
            "visibility": "private",
            "default_branch": "main",
            "default_branch_sha": "a" * 40,
            "business_purpose": "Synthetic client-site delivery fixture.",
            "responsible_owner": "Fixture owner",
            "classes": ["commercial-delivery-infrastructure"],
            "maturity": "prototype",
            "maintenance_obligation": "Owner review required before production use.",
            "economic_contribution": {"status": "unknown", "evidence": "No financial records supplied.", "currency": "USD"},
            "next_objective": "Validate a customer problem and delivery scope.",
            "classification_evidence": ["Provider metadata and approved fixture description."],
            "confidence": "high",
            "publication_hold": True,
        }],
    }


def asset():
    return {
        "schema": "evident.marketing-asset-manifest/1",
        "manifest_id": "fixture",
        "generated_at": "2026-12-17T00:00:00Z",
        "assets": [{
            "asset_id": "fixture-home-desktop",
            "project_repository": "owner/site",
            "project_class": "company-demonstration",
            "source_revision": "a" * 40,
            "source_route": "/",
            "capture_environment": "Chromium 1440x1000",
            "variants": [{"path": "assets/fixture.png", "kind": "source-png", "width": 1440, "height": 1000, "sha256": "b" * 64}],
            "rights_status": "synthetic-owned",
            "approval_status": "approved",
            "permitted_uses": ["public website"],
            "digest": "c" * 64,
            "classification": "public",
        }],
    }


class CommercialGovernanceTests(unittest.TestCase):
    def validate(self, kind, value):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.json"
            path.write_text(json.dumps(value), encoding="utf-8")
            if kind == "repository":
                return commercial.validate_repository_register(path)
            return commercial.validate_asset_manifest(path)

    def test_valid_repository_register(self):
        self.assertEqual(self.validate("repository", repository())["status"], "PASS")

    def test_unknown_financials_cannot_include_amounts(self):
        value = repository()
        value["repositories"][0]["economic_contribution"]["revenue"] = 1000
        with self.assertRaises(commercial.ValidationError):
            self.validate("repository", value)

    def test_duplicate_repository_identity_is_rejected(self):
        value = repository()
        value["repositories"].append(copy.deepcopy(value["repositories"][0]))
        with self.assertRaises(commercial.ValidationError):
            self.validate("repository", value)

    def test_public_asset_requires_rights_and_approval(self):
        self.assertEqual(self.validate("asset", asset())["status"], "PASS")
        for status in ("review-required", "do-not-publish", "unknown"):
            value = asset()
            value["assets"][0]["rights_status"] = status
            with self.subTest(status=status), self.assertRaises(commercial.ValidationError):
                self.validate("asset", value)

    def test_public_asset_cannot_be_unapproved(self):
        value = asset()
        value["assets"][0]["approval_status"] = "captured"
        with self.assertRaises(commercial.ValidationError):
            self.validate("asset", value)


if __name__ == "__main__":
    unittest.main()
