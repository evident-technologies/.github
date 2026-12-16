#!/usr/bin/env python3
"""Offline public-source checks; no network, provider access, or mutation.

This verifies bounded source contracts, not product availability, legal rights,
secret absence, GitHub rendering, or live runner authorization.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET

BASELINE = "743fc9ca2136ed0187f2730d5a736ba7fd88bae9"
REVIEWED_ISSUE_FORMS = frozenset({
    ".github/ISSUE_TEMPLATE/bug_report.yml",
    ".github/ISSUE_TEMPLATE/feature_request.yml",
    ".github/ISSUE_TEMPLATE/config.yml",
})
REVIEWED_WORKFLOWS = frozenset({".github/workflows/static-shell.yml"})
APPROVED_CODEOWNERS_SHA256 = '80f5d8a3fd949eee761d542aa895611830c5124dc7a3c9583a4a384f168ee179'
APPROVED_PR27_SHA = 'b88f7ef2784674405201cc253a2c1f3f5982d21c'
APPROVED_PR27_FILES = {'.github/workflows/security-secret-scan.yml': 'a68ee02030254b3eba30742164c5179a97e7f2bf9fc46d6d543c904cd0bd3b83', '.github/workflows/security-secret-scan-qualification.yml': '6f4b5af3f6bad2b032199eb361ddb852878b5dc0fc34b6b059345d424a092bdc', 'scripts/qualify-secret-scan.cjs': '8b7f260c6d470f36e56794f03f787fbedee17728adcac9e46e2067d42c64d077', 'scripts/test-secret-scan-original.py': 'c44de1961293a6aa1da66a6ace0b52ef0cc8dc24e7efa72b344d7d93140d03e4'}

BASELINE_SCANNER_SHA256 = '0405a1c0611cc357f4811fd467036d0cbbee9748b8995b0f6ebbe2285395040b'

def integration_errors(actual, record):
    """Admit only the complete exact reviewed integration, never partial drift."""
    if record != {"head": APPROVED_PR27_SHA, "files": APPROVED_PR27_FILES}:
        return ["approved integration record changed"]
    additions = set(APPROVED_PR27_FILES) - {".github/workflows/security-secret-scan.yml"}
    if not any(actual.get(p) is not None for p in additions):
        return [] if actual.get(".github/workflows/security-secret-scan.yml") == BASELINE_SCANNER_SHA256 else ["unapproved baseline scanner"]
    return [] if actual == APPROVED_PR27_FILES else ["incomplete or changed approved integration"]


BRAND_RETIREMENT_BASE = '312acc560750a87631d6b058fdd9c97dd80da2f4'
BRAND_RETIRED = {'brand/candidates/README.md': '6e635595edc680d999424ff7fb866fee1739e039c2922337de5bdc18879d42d8', 'brand/candidates/candidate-a-lockup-dark.svg': '24684cb9514d27f794e1a6ef20a9f1d89361bafb51ff6e9852d25e095787af12', 'brand/candidates/candidate-a-lockup-light.svg': '539c1fece9e1b4fc88e033c082b7d348a572a1d68b13726814265fb464d3b8f7', 'brand/candidates/candidate-a-mark.svg': '42d1c85dd14fb89537355fdef405beb6e5efef9c262d8a02a39a41f6bdc30b26', 'brand/candidates/candidate-a-mono.svg': '5f4acabf1613f6f1b6b8111966804eb5722e961da11eb05eb77c10cff958bc5d', 'brand/candidates/candidate-a-reversed.svg': '70425a5c3db4b8671ef774b01c776ac321f48d61c9a7922a049a1e14e1c32669', 'brand/candidates/candidate-b-lockup-dark.svg': '92a0164b19a680d36c89dd48308ddea0a93c244ad1b9c885229e6ee9df1d16a9', 'brand/candidates/candidate-b-lockup-light.svg': '1c49704a202581b72f751375570a69bd582dacf16fb068adf094fc681bfda323', 'brand/candidates/candidate-b-mark.svg': 'f2aacdbd2e367aa1d5f29abe4a8e5bd7632e7c95c93bb4656e1b87cf9688b5fc', 'brand/candidates/candidate-b-mono.svg': '4cf60053f6bb5218d60829f25d9c0fa8ede09cbbdd73159e579f6f0d45c7a6a1', 'brand/candidates/candidate-b-reversed.svg': '6414b23f33c46c8df919d836037773e848b169fe2d085b7c7a291cdf2c7699bd', 'brand/candidates/identity-review.svg': 'ee3adb10a19be4c61dd8f33211d2ea7b52c5f0dd2081141cb0ca6c709c0894a9', 'brand/candidates/manifest.json': '04138a169b8e0aa48f5f057e24b6936a22d510951fd3d4a6677f6dd981585f26', 'brand/candidates/tokens.json': '52a8f1266cdb0b8ac7080876744da52003f887f686bf80c87b0181adf9f333c8', 'brand/evident-technologies-brandboard.png': '358a904c02d59679b3d1c2060ce12ee3fbc103bff42c684b4398d9649531cb35', 'brand/evident-technologies-brandboard.svg': '60f0c825670d58b5c70ec47604916f1a1aeb937ac062ff2308469e0193c0a0da', 'brand/evident-technologies-construction.svg': '6e0de98119250ac21eeba8540bfbbee344bab78b1b67933364b47ad1f14325ca', 'brand/evident-technologies-favicon-32.png': 'dbc496696ab2842098fcacd8e5d70c097bb69b411f1ad0da4d56d497207c1fe8', 'brand/evident-technologies-icon-512.png': 'f6c4a4db5497f1fa84258161c44a851239d123717b5bedd7455008245efd728b', 'brand/evident-technologies-icon-mono.svg': '08757c475a534989f5abfee3455ab7976150090c287091366e64bec8974a6bfb', 'brand/evident-technologies-icon.svg': '8f82334c64ea7050d39d13b82f78abb4335c8a111accb98749e7d69924214ba0', 'brand/evident-technologies-logo-mono.svg': '9b16a0f46946dc3bab3baba24a8fd2b7da31e0ecd0f19b104b1c89a20d4eaf2a', 'brand/evident-technologies-logo-primary.svg': '1467e6df3d3f25c5b5131f831b67247a41d6a5fd142661f834d132cbe0fff633', 'brand/evident-technologies-logo-reversed.svg': '1063e2fb0af6f223daec47ba7553c71ec69a640c03e29f630aea79bf1fcad9f0', 'brand/evident-technologies-logo-stacked.svg': '501ed772aa48723ef638ac0a3ae01579557b30e77754bfe4b3c11029d1921eb3', 'brand/evident-technologies-wordmark.svg': 'e7c0ecb7d31d8d7743c1f569e5a471bbe500d132889d90332e2b2d222434c2bf'}
BRAND_APPROVED = {'brand/approved/corporate-lockup.webp': 'f0a4bef0df1f86a1d48ce65f959578d3ce2181255dbc341c72781054c502ce9e', 'brand/approved/corporate-seal.webp': 'c7e73f18a13e5e2703bb4455817ec4d848611b968d498514abab5a596612bb23', 'brand/approved/corporate-shield.webp': 'f5478c42f75098cd7bb424ef58d639123151d56aca9a66a16d5f54d8c4f9bcdd', 'brand/approved/evident-seal-180.png': '8bd70015c90626361244ad1b665b127348d43c9a0e0fdaf698b185778294356f', 'brand/approved/evident-seal-192.png': 'd4db43fcafb83603cb07cded4ba6c44e94a378d2784b50bb1d98bc0064d9701a', 'brand/approved/evident-seal-512.png': '770fa36a227ad50e91b6f71e090566c77194401dabd3d41b39fc02bbb93216ed', 'brand/approved/evident-seal-maskable-512.png': '616bd5c0b7b2e86ae5cd24d03e3e24d763962ea9b2fa42a4f6b0ff2a098c646d', 'brand/approved/evident-social-seal-1200x630.jpg': 'b5bf9f56ea81219b6d9bca6abbb67c1a29ef6377db4ae70d6b79a253c1a76b35', 'brand/approved/favicon.ico': '3a77ce165df3d78097246040598d8f5f39c6b4420833dea2ce4b066b0ed0371d'}
BRAND_ROLES = {'shield': 'approved/corporate-shield.webp', 'seal': 'approved/corporate-seal.webp', 'historicLockup': 'approved/corporate-lockup.webp', 'appleTouch': 'approved/evident-seal-180.png', 'app192': 'approved/evident-seal-192.png', 'app512': 'approved/evident-seal-512.png', 'maskable512': 'approved/evident-seal-maskable-512.png', 'social': 'approved/evident-social-seal-1200x630.jpg', 'faviconIco': 'approved/favicon.ico'}
BRAND_LEGACY = {'brand/brand.css': '7bebc050b168f602f78c4bef95c0a8e83036e5127065145f0d32268d36709c9b', 'brand/tokens.json': 'b9dad417a09d845c18a072ea9aba89ff79c3595f545aeb70520c5a9f4d2ad536', 'brand/evident-technologies-usage-icons.svg': 'a52ee463cab55d002b2f8fb1e8cb3aa7efce9813dc0921a944da8f0ddada108d'}
BRAND_PACKAGE_SHA256 = 'b4d675a1b440d13da2b92eba0567e4839521f72ec381f1a80dff0de2337aaa2f'

SVG_NS = "{http://www.w3.org/2000/svg}"


def codeowners_errors(text: str) -> list[str]:
    rules = [line.strip() for line in text.splitlines()
             if line.strip() and not line.lstrip().startswith("#")]
    return [] if rules == ["* @devontyler"] else ["approved CODEOWNER routing changed"]


def source_paths(root: Path) -> list[Path]:
    result = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        check=True, capture_output=True,
    )
    return sorted({root / name.decode() for name in result.stdout.split(b"\0") if name})


def contrast(a: str, b: str) -> float:
    def luminance(color: str) -> float:
        channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in channels]
        return sum(v * weight for v, weight in zip(linear, (0.2126, 0.7152, 0.0722)))
    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


class ImageReferences(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.references: list[str] = []
        self.errors: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr = dict(attrs)
        if tag == "img" and "alt" not in attr:
            self.errors.append("image missing alt attribute")
        for key in ("src", "href", "srcset"):
            if attr.get(key):
                self.references.append(str(attr[key]))


def issue_form_errors(name: str, data: dict) -> list[str]:
    """Check public routing and privacy independently of file fingerprints."""
    errors: list[str] = []
    if name == "config.yml":
        if str(data.get("blank_issues_enabled")).lower() != "false":
            errors.append("blank issue bypass enabled")
        links = data.get("contact_links", [])
        security = "https://github.com/evident-technologies/.github/blob/main/SECURITY.md"
        if not isinstance(links, list) or not any(
            isinstance(row, dict) and row.get("url") == security for row in links
        ):
            errors.append("private security routing missing")
        return errors
    body = data.get("body", [])
    if not data.get("name") or not data.get("description") or not isinstance(body, list) or not body:
        return ["issue form identity or body missing"]
    fields = [row for row in body if isinstance(row, dict) and row.get("type") != "markdown"]
    ids = [row.get("id") for row in fields]
    if not ids or any(not isinstance(value, str) or not value for value in ids):
        errors.append("issue form IDs missing or duplicated")
    elif len(ids) != len(set(ids)):
        errors.append("issue form IDs missing or duplicated")
    consent = False
    routing = False
    allowed = {"markdown", "input", "textarea", "dropdown", "checkboxes", "upload"}
    for row in body:
        if not isinstance(row, dict) or row.get("type") not in allowed:
            errors.append("unsupported issue form element")
            continue
        attrs = row.get("attributes", {})
        if not isinstance(attrs, dict):
            errors.append("issue form attributes missing")
            continue
        if row["type"] != "markdown" and not attrs.get("label"):
            errors.append("issue form field label missing")
        if row["type"] == "checkboxes":
            options = attrs.get("options", [])
            if isinstance(options, list):
                consent |= any(isinstance(option, dict) and
                               str(option.get("required")).lower() == "true" and
                               any(word in str(option.get("label", "")).lower()
                                   for word in ("sensitive", "confidential"))
                               for option in options)
        if row["type"] == "markdown":
            routing |= ("https://github.com/evident-technologies/.github/blob/main/"
                        in str(attrs.get("value", "")))
    if not consent:
        errors.append("required public privacy consent missing")
    if not routing:
        errors.append("organization policy routing missing")
    return errors


def static_shell_errors(data: dict, callee: dict) -> list[str]:
    """Constrain the compatibility wrapper to portable, read-only static builds."""
    errors: list[str] = []
    if set(data.get("on", {})) != {"workflow_call"}:
        errors.append("static-shell must remain callable only")
    if data.get("permissions") != {"contents": "read"}:
        errors.append("static-shell token must be read-only")
    if set(data.get("jobs", {})) != {"ci"}:
        return errors + ["static-shell job contract changed"]
    job = data["jobs"]["ci"]
    if set(job) != {"uses", "with"}:
        errors.append("static-shell must not pass secrets, environments, or extra execution")
    if job.get("uses") != "./.github/workflows/static-site-ci.yml":
        errors.append("static-shell must call the supported top-level CI entry point")
    args = job.get("with", {})
    expected = {"node-version": "22", "package-manager": "npm", "install-command": "npm ci",
                "lint-command": "npm run lint", "build-command": "npm run build",
                "output-path": "dist", "runs-on": '["ubuntu-24.04"]'}
    if args != expected:
        errors.append("static-shell portable npm build contract changed")
    if callee.get("permissions") != {"contents": "read"}:
        errors.append("static-shell callee token boundary changed")
    declared = callee.get("on", {}).get("workflow_call", {}).get("inputs", {})
    if not set(args) <= set(declared):
        errors.append("static-shell passes unsupported callee inputs")
    for name, definition in declared.items():
        if str(definition.get("required")).lower() == "true" and name not in args:
            errors.append("static-shell omits required callee input")
    return errors


def verify(root: Path) -> tuple[list[str], list[str], dict[str, int]]:
    errors: list[str] = []
    warnings: list[str] = []
    paths = source_paths(root)
    counts = {"files": len(paths), "markdown": 0, "svg": 0, "png": 0, "json": 0, "yaml": 0}

    def fail(path: Path, message: str) -> None:
        errors.append(f"{path.relative_to(root)}: {message}")

    for path in paths:
        if not path.is_file():
            fail(path, "source file missing")
            continue
        suffix = path.suffix.lower()
        try:
            if suffix == ".md":
                counts["markdown"] += 1
                text = path.read_text()
                # Exclude fenced examples from link and heading checks.
                prose = re.sub(r"^```[^\n]*\n.*?^```\s*$", "", text, flags=re.M | re.S)
                levels = [len(m) for m in re.findall(r"^(#{1,6})\s", prose, re.M)]
                if not levels or levels[0] != 1 or levels.count(1) != 1:
                    fail(path, "expected one leading level-one heading")
                if any(b > a + 1 for a, b in zip(levels, levels[1:])):
                    fail(path, "skipped heading level")
                parser = ImageReferences()
                parser.feed(prose)
                for message in parser.errors:
                    fail(path, message)
                refs = re.findall(r"!?\[[^\]]*\]\(([^\s)]+)(?:\s+[^)]*)?\)", prose)
                for ref in refs + parser.references:
                    parsed = urlsplit(ref.strip("<>"))
                    if parsed.scheme or parsed.netloc or not parsed.path:
                        continue
                    target = (path.parent / unquote(parsed.path)).resolve()
                    if not target.is_relative_to(root) or not target.exists():
                        fail(path, "missing or out-of-repository relative destination")
                if re.search(r"!\[\s*\]\(", prose):
                    fail(path, "Markdown image lacks meaningful alternative text")
                if "cdn.jsdelivr.net" in prose:
                    fail(path, "obsolete CDN recommendation")
            elif suffix == ".json":
                counts["json"] += 1
                json.loads(path.read_text())
            elif suffix == ".svg":
                counts["svg"] += 1
                raw = path.read_text()
                if re.search(r"<!DOCTYPE|<!ENTITY", raw, re.I):
                    fail(path, "SVG entity or document type declaration")
                tree = ET.fromstring(raw)
                if tree.tag != SVG_NS + "svg" or "viewBox" not in tree.attrib:
                    fail(path, "SVG namespace or viewBox missing")
                for elem in tree.iter():
                    tag = elem.tag.split("}")[-1].lower()
                    if tag in {"script", "foreignobject", "image", "iframe", "animate", "set"}:
                        fail(path, "SVG active or embedded content")
                    for key, value in elem.attrib.items():
                        attr = key.split("}")[-1].lower()
                        if attr.startswith("on") or (attr == "href" and not value.startswith("#")):
                            fail(path, "SVG event or external reference")
                        if re.search(r"url\(\s*['\"]?(?!#)[^)]+\)", value, re.I):
                            fail(path, "SVG external resource")
                if "candidates" in path.parts:
                    if tree.get("role") != "img" or tree.find(SVG_NS + "title") is None or tree.find(SVG_NS + "desc") is None:
                        fail(path, "candidate SVG accessible name or description missing")
            elif suffix == ".png":
                counts["png"] += 1
                raw = path.read_bytes()
                if raw[:8] != b"\x89PNG\r\n\x1a\n" or len(raw) < 24:
                    fail(path, "invalid PNG signature")
                else:
                    width, height = struct.unpack(">II", raw[16:24])
                    if not width or not height:
                        fail(path, "invalid PNG dimensions")
            elif suffix in {".yml", ".yaml"}:
                counts["yaml"] += 1
                try:
                    import yaml
                except ImportError:
                    if "YAML parsing unavailable: install through the approved toolchain" not in warnings:
                        warnings.append("YAML parsing unavailable: install through the approved toolchain")
                else:
                    # BaseLoader preserves GitHub's 'on' key under YAML 1.1 parsers.
                    data = yaml.load(path.read_text(), Loader=yaml.BaseLoader)
                    if not isinstance(data, dict):
                        fail(path, "YAML mapping expected")
                    elif path.parent == root / ".github/workflows" and not {"on", "jobs"} <= data.keys():
                        fail(path, "top-level workflow needs on and jobs")
                    elif str(path.relative_to(root)) in REVIEWED_ISSUE_FORMS:
                        for message in issue_form_errors(path.name, data):
                            fail(path, message)
                    if str(path.relative_to(root)) in REVIEWED_WORKFLOWS:
                        callee = yaml.load((root / ".github/workflows/static-site-ci.yml").read_text(),
                                           Loader=yaml.BaseLoader)
                        for message in static_shell_errors(data, callee):
                            fail(path, message)
        except (ValueError, ET.ParseError, UnicodeError) as exc:
            fail(path, f"parse error ({type(exc).__name__})")

    audit_path = root / "docs/documentation-audit.json"
    audit = json.loads(audit_path.read_text())
    documents = audit["documents"]
    if {item["path"] for item in documents} != {
        str(path.relative_to(root)) for path in paths if path.suffix == ".md"
    }:
        fail(audit_path, "Markdown audit does not cover every public document")
    required = {"purpose", "intake_classification", "identified_issue", "proposed_treatment",
                "source_authority", "acceptance_criteria", "final_disposition"}
    for item in documents:
        if not all(item.get(key) for key in required):
            fail(audit_path, "incomplete purpose, authority, treatment, or acceptance record")
        if any(source not in audit["sources"] for source in item.get("source_authority", [])):
            fail(audit_path, "unknown source authority identifier")
    for name in ("README.md", "profile/README.md"):
        if "Clear systems. Accountable technology." not in (root / name).read_text():
            fail(root / name, "owner-selected public positioning missing")

    def historical(path: str) -> bytes:
        return subprocess.run(["git", "-C", str(root), "show", f"{BRAND_RETIREMENT_BASE}:{path}"],
                              check=True, capture_output=True).stdout

    # Preserve historical candidate checks against immutable Git objects, not active paths.
    candidates = "brand/candidates/"
    manifest = json.loads(historical(candidates + "manifest.json"))
    if manifest.get("status") != "PROPOSED_UNAPPROVED" or manifest.get("approval") is not None:
        fail(root / "brand/manifest.json", "historical candidate approval contract changed")
    listed = {item["path"] for item in manifest["assets"]}
    expected = {Path(p).name for p in BRAND_RETIRED if p.startswith(candidates)
                and Path(p).suffix in {".svg", ".json"} and Path(p).name != "manifest.json"}
    if listed != expected:
        fail(root / "brand/manifest.json", "historical candidate inventory mismatch")
    for item in manifest["assets"]:
        if hashlib.sha256(historical(candidates + item["path"])).hexdigest() != item["sha256"]:
            fail(root / "brand/manifest.json", "historical candidate fingerprint mismatch")
    tokens = json.loads(historical(candidates + "tokens.json"))
    for pair in tokens["pairs"]:
        if contrast(tokens["palette"][pair["foreground"]], tokens["palette"][pair["background"]]) < pair["minimum"]:
            fail(root / "brand/manifest.json", "historical candidate contrast failed")
    for name, digest in BRAND_RETIRED.items():
        if (root / name).exists() or hashlib.sha256(historical(name)).hexdigest() != digest:
            fail(root / name, "retirement path present or historical fingerprint mismatch")
    brand = json.loads((root / "brand/manifest.json").read_text())
    if brand["assets"] != BRAND_ROLES or {"brand/" + name for name in brand["assets"].values()} != set(BRAND_APPROVED):
        fail(root / "brand/manifest.json", "role inventory mismatch")
    if brand.get("tokens") != "tokens.json" or brand.get("css") != "brand.css":
        fail(root / "brand/manifest.json", "compatibility destinations changed")
    for name, digest in BRAND_LEGACY.items():
        path = root / name
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            fail(path, "legacy compatibility byte drift")
    if brand.get("status") != "PROPOSED_CONVERGENCE":
        fail(root / "brand/manifest.json", "unreviewed brand status")
    for name, digest in BRAND_APPROVED.items():
        path = root / name
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            fail(path, "approved artwork missing or changed")
    if (root / "brand/approved/corporate-seal.webp").read_bytes() != (root / "profile/assets/evident-corporate-seal.webp").read_bytes():
        fail(root / "brand/approved/corporate-seal.webp", "seal differs from public organization profile")
    source = json.loads((root / "brand/source-inventory.json").read_text())
    original = json.loads(historical("brand/source-inventory.json"))
    if source["assets"] != original["assets"]:
        fail(root / "brand/source-inventory.json", "historical inventory changed")
    if source.get("retirement_revision") != BRAND_RETIREMENT_BASE or {x["path"]: x["sha256"] for x in source["retired_assets"]} != BRAND_RETIRED:
        fail(root / "brand/source-inventory.json", "retirement record mismatch")
    if {x["path"]: x["sha256"] for x in source["approved_role_assets"]} != BRAND_APPROVED:
        fail(root / "brand/source-inventory.json", "replacement fingerprint record mismatch")
    for item in source["assets"]:
        path = root / item["path"]
        data = historical(item["path"]) if item["path"] in BRAND_RETIRED else path.read_bytes() if path.is_file() else b""
        if hashlib.sha256(data).hexdigest() != item["sha256"]:
            fail(path, "preserved brand source changed or missing")

    inventory = json.loads((root / "docs/source-inventory.json").read_text())
    if inventory.get("baseline") != BASELINE:
        fail(root / "docs/source-inventory.json", "baseline identity drift")
    baseline_paths = set(subprocess.run(
        ["git", "-C", str(root), "ls-tree", "-r", "--name-only", BASELINE],
        check=True, capture_output=True, text=True,
    ).stdout.splitlines())
    if {item["path"] for item in inventory["files"]} != baseline_paths:
        fail(root / "docs/source-inventory.json", "baseline inventory is incomplete")
    integration_record = inventory.get("approved_integration")
    integration_actual = {name: hashlib.sha256((root / name).read_bytes()).hexdigest()
                          if (root / name).is_file() else None for name in APPROVED_PR27_FILES}
    integration_present = any(integration_actual[name] is not None for name in APPROVED_PR27_FILES
                              if name != ".github/workflows/security-secret-scan.yml")
    for message in integration_errors(integration_actual, integration_record):
        fail(root / "docs/source-inventory.json", message)
    for item in inventory["files"]:
        name = item["path"]
        original = subprocess.run(
            ["git", "-C", str(root), "show", f"{BASELINE}:{name}"],
            check=True, capture_output=True,
        ).stdout
        original_hash = hashlib.sha256(original).hexdigest()
        if item["sha256"] != original_hash:
            fail(root / "docs/source-inventory.json", "baseline fingerprint does not match Git source")
        protected = (
            (name.startswith((".github/workflows/", "governance/", ".github/ISSUE_TEMPLATE/"))
             and name not in REVIEWED_ISSUE_FORMS and name not in REVIEWED_WORKFLOWS)
            or Path(name).suffix in {".svg", ".png"}
            or name in {".github/CODEOWNERS", ".github/dependabot.yml", "action-pins.json",
                        "scripts/ship.sh", "scripts/validate-runner-fabric.py", "brand/package.json"}
        )
        if item["preserve_bytes"] != protected:
            fail(root / "docs/source-inventory.json", "protected-source classification changed")
        if protected:
            path = root / name
            actual = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
            expected_hash = APPROVED_CODEOWNERS_SHA256 if name == ".github/CODEOWNERS" else original_hash
            if name == ".github/workflows/security-secret-scan.yml" and integration_present:
                expected_hash = APPROVED_PR27_FILES[name]
            # Only these exact retired paths may be absent; baseline bytes above remain checked.
            if name in BRAND_RETIRED:
                if actual is not None:
                    fail(path, "retired baseline asset unexpectedly present")
                continue
            if name == "brand/package.json":
                expected_hash = BRAND_PACKAGE_SHA256
            if actual != expected_hash:
                fail(path, "protected baseline source changed")
            if name == ".github/CODEOWNERS":
                if item.get("approved_revision_sha256") != APPROVED_CODEOWNERS_SHA256:
                    fail(path, "approved CODEOWNERS revision record changed")
                for message in codeowners_errors(path.read_text()):
                    fail(path, message)
    # CSS compatibility is a separate contract from repaired syntax/comments.
    css_path = root / "brand/brand.css"
    css = css_path.read_text()
    old = subprocess.run(["git", "-C", str(root), "show", f"{BASELINE}:brand/brand.css"], check=True, capture_output=True, text=True).stdout
    declarations = lambda text: dict(re.findall(r"(--et-[\w-]+)\s*:\s*([^;]+);", text))
    if declarations(css) != declarations(old):
        fail(css_path, "existing CSS variable names or values changed")
    if css.count("/*") != css.count("*/") or css.count("{") != css.count("}"):
        fail(css_path, "unbalanced CSS comments or blocks")
    changes_path = root / "docs/change-manifest.json"
    changes = json.loads(changes_path.read_text())
    changed = set(subprocess.run(
        ["git", "-C", str(root), "diff", "--name-only", BASELINE],
        check=True, capture_output=True, text=True,
    ).stdout.splitlines())
    changed.update(subprocess.run(
        ["git", "-C", str(root), "ls-files", "--others", "--exclude-standard"],
        check=True, capture_output=True, text=True,
    ).stdout.splitlines())
    if changes.get("approved_integration") != integration_record:
        fail(changes_path, "changed-file integration record mismatch")
    integration_paths = set(APPROVED_PR27_FILES) if integration_present else set()
    if {item["path"] for item in changes["files"]} | integration_paths != changed:
        fail(changes_path, "changed-file manifest does not match Git scope")
    if {x["path"]: x["sha256"] for x in changes["retired_assets"]} != BRAND_RETIRED:
        fail(changes_path, "retirement manifest mismatch")
    for item in changes["files"]:
        if item["path"] in BRAND_RETIRED:
            if item.get("change") != "deleted" or item["sha256"] != BRAND_RETIRED[item["path"]] or (root / item["path"]).exists():
                fail(changes_path, "retired changed-file record mismatch")
            continue
        if item["path"] == "docs/change-manifest.json":
            continue  # A manifest cannot contain its own digest; Git binds it.
        path = root / item["path"]
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            fail(changes_path, "changed-file fingerprint mismatch")
    return errors, warnings, counts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    errors, warnings, counts = verify(args.root.resolve())
    for message in errors:
        print("FAIL:", message)
    for message in warnings:
        print("UNVERIFIED:", message)
    print(json.dumps(counts, sort_keys=True))
    print(f"public-source-verification: {'FAIL' if errors else 'PASS'}; warnings={len(warnings)}")
    return 1 if errors else 2 if warnings else 0


if __name__ == "__main__":
    sys.exit(main())
