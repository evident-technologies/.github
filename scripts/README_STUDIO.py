#!/usr/bin/env python3
"""Render and verify the public corporate marketing README surfaces."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

BEGIN = "<!-- EVIDENT-MARKETING:BEGIN -->"
END = "<!-- EVIDENT-MARKETING:END -->"
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "marketing.json"
TARGETS = {
    "root": ROOT / "README.md",
    "profile": ROOT / "profile" / "README.md",
    "services": ROOT / "Services" / "README.md",
}


def load_source() -> dict:
    with SOURCE.open(encoding="utf-8") as handle:
        source = json.load(handle)
    if source.get("schema") != "evident.marketing/1":
        raise ValueError("unsupported marketing source schema")
    return source


def links(source: dict) -> str:
    return " · ".join(f"[{item['label']}]({item['url']})" for item in source["navigation"])


def common(source: dict, surface: str) -> str:
    company = source["company"]
    inquiry = source["inquiry"]
    services = source["services"]
    portfolio = source["portfolio"]
    gallery_path = {
        "root": portfolio["asset_gallery"]["path"],
        "profile": "../" + portfolio["asset_gallery"]["path"],
        "services": "assets/portfolio/forge/forge-responsive-contact-sheet.webp",
    }[surface]
    if surface == "profile":
        lead = f"""# <img src="assets/evident-titanium-heading.webp" width="1200" alt="{company['name']}. {company['tagline']} {company['principles']}" />

<p align="center">
  <img src="../brand/corporate/corporate-shield.webp" width="128" alt="{company['name']} corporate shield" />
  <br />
  <img src="assets/evident-wordmark.svg" width="320" alt="{company['name']} wordmark" />
</p>

{company['description']}

{links(source)}

## Work with Evident

| Service | Business benefit |
| --- | --- |
""" + "\n".join(f"| {item['name']} | {item['benefit']} |" for item in services)
        lead += f"""

{source['qualification']}

## Evident Forge and portfolio

{portfolio['forge']['description']} Explore [website examples]({portfolio['captures'][0]['url']}) and the [Client Studio study]({portfolio['captures'][2]['url']}). The published examples are synthetic demonstrations or design studies unless a separate authorization says otherwise.

## How we work

""" + "\n".join(f"{index}. {step}" for index, step in enumerate(source["delivery"], 1))
        lead += f"""

{source['development_note']}

![Forge capture gallery]({gallery_path})

## Contact

[{inquiry['label']}]({inquiry['url']}) · [{inquiry['email']}](mailto:{inquiry['email']})

---

<!-- markdownlint-disable MD033 -->
<p align="center">
  <img src="assets/evident-corporate-seal.webp" alt="{company['name']} corporate seal" width="144" />
</p>
<p align="center">{company['name']} · {company['location']}</p>
<!-- markdownlint-enable MD033 -->

![Continuous charcoal granite foundation with an inset gold trim](assets/evident-stone-footer.svg)"""
        return lead
    if surface == "services":
        return f"""<p align="center"><a href="https://evidtech.com/"><img src="../profile/assets/evident-titanium-heading.webp" width="1200" alt="{company['name']}" /></a></p>
<p align="center">
  <img src="../brand/corporate/corporate-shield.webp" width="112" alt="{company['name']} corporate shield" />
  <br />
  <img src="../profile/assets/evident-wordmark.svg" width="280" alt="{company['name']} wordmark" />
</p>

# Practical technology for real work

**Professional websites. Practical software. A foundation you can build upon.**

{company['description']}

[{inquiry['label']}]({inquiry['url']}) · [Explore Forge]({portfolio['forge']['url']}) · [Company website](https://evidtech.com/)

## Commercial services

| Service | Business benefit | Typical scope |
| --- | --- | --- |
""" + "\n".join(f"| {item['name']} | {item['benefit']} | {item['scope']} |" for item in services) + f"""

## Delivery

""" + "\n".join(f"{index}. {step}" for index, step in enumerate(source["delivery"], 1)) + f"""

Ownership, access, licensing, hosting, support, and acceptance criteria are documented in the project agreement. {source['qualification']}

## Portfolio

| Demonstration | Classification |
| --- | --- |
""" + "\n".join(f"| [{item['label']}]({item['url']}) | {item['classification']}. {item['rights']} |" for item in portfolio["captures"]) + f"""

![Forge capture gallery]({gallery_path})

## Start with a conversation

Tell us what your business does, what is not working today, and what you want to improve.

[{inquiry['label']}]({inquiry['url']}) · [{inquiry['email']}](mailto:{inquiry['email']})

<p align="center"><img src="../profile/assets/evident-corporate-seal.webp" width="144" alt="{company['name']} corporate seal" /></p>
<p align="center">{company['name']} · {company['location']}</p>

![Evident corporate foundation](../profile/assets/evident-stone-footer.svg)"""
    return f"""# {company['name']}

{company['tagline']}

{company['description']}

{links(source)}

## Corporate directory

The organization profile is the flagship public showroom. [Services](Services/README.md) is the detailed commercial catalog. [Company and capability notes](docs/COMPANY.md), [delivery guidance](docs/SERVICES.md), and [verification](VERIFY.md) provide the governance context.

## Work with Evident

| Area | Scope |
| --- | --- |
""" + "\n".join(f"| {item['name']} | {item['scope']} |" for item in services) + f"""

{source['qualification']}

## Portfolio and status

Explore [Evident Forge]({portfolio['forge']['url']}) and [website examples]({portfolio['captures'][0]['url']}). Public demonstrations are not client authorization, production availability, certification, or a service commitment. The [capture gallery]({portfolio['asset_gallery']['path']}) contains first-party synthetic visual derivatives.

{source['development_note']}

## Navigate this repository

Read [the organization profile](profile/README.md), [the commercial catalog](Services/README.md), [the brand guide](brand/README.md), [the contribution policy](CONTRIBUTING.md), [the security policy](SECURITY.md), and [the verification guide](VERIFY.md).

## Project inquiry

[{inquiry['label']}]({inquiry['url']}) · [{inquiry['email']}](mailto:{inquiry['email']})

{company['principles']}"""


def private(source: dict) -> str:
    company = source["company"]
    services = source["services"]
    portfolio = source["portfolio"]
    inquiry = source["inquiry"]
    return f"""# {company['name']}

{company['tagline']}

<p align="center">
  <img src="https://raw.githubusercontent.com/Evident-Technologies/.github/main/brand/corporate/corporate-shield.webp" width="128" alt="{company['name']} corporate shield" />
  <br />
  <img src="https://raw.githubusercontent.com/Evident-Technologies/.github/main/profile/assets/evident-wordmark.svg" width="320" alt="{company['name']} wordmark" />
</p>

{company['description']}

[Company website](https://evidtech.com/) · [Evident Forge]({portfolio['forge']['url']}) · [Website examples]({portfolio['captures'][0]['url']}) · [{inquiry['label']}]({inquiry['url']})

## Commercial services

| Service | Business benefit |
| --- | --- |
""" + "\n".join(f"| {item['name']} | {item['benefit']} |" for item in services) + f"""

Services are delivered under an agreed project scope. {source['qualification']}

## Evident Forge

Forge brings structured design, website engineering, and disciplined project delivery together. [Explore the Forge practice]({portfolio['forge']['url']}), compare [responsive website examples]({portfolio['captures'][0]['url']}), or review the [Client Studio design study]({portfolio['captures'][2]['url']}).

These are synthetic demonstrations or design studies unless a separate authorization says otherwise. They do not expose private projects, client records, or internal implementation.

## How we work

""" + "\n".join(f"{index}. {step}" for index, step in enumerate(source["delivery"], 1)) + f"""

## Research and product direction

{source['development_note']}

## Project inquiry

[{inquiry['label']}]({inquiry['url']}) · [{inquiry['email']}](mailto:{inquiry['email']})

<!-- Engineering documentation below this marker remains manually maintained. -->"""


def render(surface: str, source: dict) -> str:
    return f"{BEGIN}\n\n{private(source) if surface == 'private' else common(source, surface)}\n\n{END}\n"


def replace_managed(path: Path, block: str, preserve_engineering: bool = False) -> str:
    current = path.read_text(encoding="utf-8") if path.exists() else ""
    pattern = re.compile(re.escape(BEGIN) + r".*?" + re.escape(END), re.DOTALL)
    if pattern.search(current):
        return pattern.sub(block.rstrip(), current).rstrip() + "\n"
    if current.strip():
        if preserve_engineering:
            marker = current.find("## About This Repository")
            engineering = current[marker:] if marker >= 0 else current
            return block.rstrip() + ("\n\n" + engineering.lstrip() if engineering else "") + "\n"
        return block.rstrip() + "\n\n" + current.lstrip()
    return block


def bootstrap_public(path: Path, block: str) -> str:
    """Keep the reviewed governance/platform appendix when adding first markers."""
    current = path.read_text(encoding="utf-8") if path.exists() else ""
    relative = path.relative_to(ROOT).as_posix()
    starts = {
        "README.md": "## Governance and rights",
        "profile/README.md": "## One company, a connected platform",
        "Services/README.md": "## Beyond the website",
    }
    start = current.find(starts.get(relative, ""))
    appendix = current[start:] if start >= 0 else ""
    if relative == "profile/README.md" and appendix:
        footer = appendix.find("\n---\n")
        if footer >= 0:
            appendix = appendix[:footer]
    if relative == "Services/README.md" and appendix:
        next_section = appendix.find("\n## Start with a conversation")
        if next_section >= 0:
            appendix = appendix[:next_section]
    return block.rstrip() + ("\n\n" + appendix.strip() if appendix else "") + "\n"


def check(source: dict, private_path: Path | None = None) -> list[str]:
    failures = []
    for surface, path in TARGETS.items():
        expected = render(surface, source)
        if not path.exists() or replace_managed(path, expected) != path.read_text(encoding="utf-8"):
            failures.append(str(path.relative_to(ROOT)))
    if private_path is not None:
        expected = render("private", source)
        if not private_path.exists() or replace_managed(private_path, expected) != private_path.read_text(encoding="utf-8"):
            failures.append(str(private_path))
    return failures


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--private", type=Path)
    args = parser.parse_args()
    source = load_source()
    targets = dict(TARGETS)
    if args.private:
        targets["private"] = args.private
    failures = check(source, args.private)
    if args.check:
        if failures:
            print("Marketing drift detected:")
            print("\n".join(f"  {item}" for item in failures))
            return 1
        print("Marketing README surfaces are deterministic.")
        return 0
    for surface, path in targets.items():
        block = render(surface, source)
        if surface == "private":
            path.write_text(replace_managed(path, block, preserve_engineering=True), encoding="utf-8")
        else:
            path.write_text(bootstrap_public(path, block), encoding="utf-8")
    print(f"Rendered {len(targets)} README surfaces.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
