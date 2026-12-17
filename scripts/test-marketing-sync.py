#!/usr/bin/env python3
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "README_STUDIO.py"


class MarketingSyncTests(unittest.TestCase):
    def test_source_has_public_safe_service_and_portfolio_classifications(self):
        source = json.loads((ROOT / "docs" / "marketing.json").read_text())
        self.assertEqual(source["schema"], "evident.marketing/1")
        self.assertTrue(source["services"])
        self.assertTrue(source["portfolio"]["captures"])
        self.assertTrue(all(item["classification"] for item in source["portfolio"]["captures"]))

    def test_all_managed_surfaces_are_deterministic(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--check"],
            cwd=ROOT,
            text=True,
            capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_manual_content_survives_managed_replacement(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "README.md"
            target.write_text("manual engineering notes\n")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "--private", str(target)],
                cwd=ROOT,
                text=True,
                capture_output=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("manual engineering notes", target.read_text())
            self.assertIn("EVIDENT-MARKETING:BEGIN", target.read_text())


if __name__ == "__main__":
    unittest.main()
