# IP Chain-of-Title Register — Draft

```
Status: Drafted
Authority: Not adopted
Legal effect: None
Owner: Devon Tyler Barber, Manager
Approver: Pending
Effective date: Not established
Review date: Pending
Professional review: Required — IP attorney
Confidentiality: Private Governance
```

## Purpose

Inventory intellectual-property assets and track ownership claims, evidence,
and verification status.

## Ownership Fields

For each asset, the following fields are tracked separately:

| Field | Definition |
|---|---|
| Repository owner | Entity that controls the repository |
| Asserted product owner | Entity asserted as owner in metadata or policy |
| Verified legal owner | Entity confirmed through executed assignment or legal review |
| IP assignment status | Whether an executed IP assignment exists |
| Professional review status | Whether IP attorney has reviewed |

## IP Inventory

| Asset | Repository Owner | Asserted Owner | Verified Legal Owner | IP Assignment | Professional Review |
|---|---|---|---|---|---|
| ICU source code | Evident Technologies LLC (platform repo) | Evident Technologies LLC (per IP_POLICY.md) | Verification required | Not verified | Required — IP attorney |
| Shared packages (56) | Evident Technologies LLC (platform repo) | Evident Technologies LLC (per IP_POLICY.md) | Verification required | Not verified | Required — IP attorney |
| ICU database schemas | Evident Technologies LLC | Evident Technologies LLC | Verification required | Not verified | Required — IP attorney |
| Lumen/Triage AI prompts | Evident Technologies LLC | Evident Technologies LLC (per AGENTS.md) | Verification required | Not verified | Required — IP attorney |
| Brand/logo designs | Evident Technologies LLC | Evident Technologies LLC (per IP_POLICY.md) | Verification required | Not verified | Required — IP attorney + trademark search |
| Domain names | Unknown (registrant not verified) | Unknown | Verification required | N/A | Required — verify registrant |
| Music (VLP) | Unknown (vigil-landry-price repo) | Unknown | Verification required | Not verified | Required — IP attorney |
| Civic documents (AC Civic Record) | Unknown (ac-civic-record repo) | Unknown | Verification required | Varies by document | Required — classify per document |
| eng.traineddata | Tesseract project (Apache 2.0) | Tesseract project | Third-party licensed | N/A (open source) | None required |
| Legal knowledge base | Evident Technologies LLC | Evident Technologies LLC | Verification required | Not verified | Required — classify public domain vs proprietary |
| Tillerstead source code | Evident Technologies LLC (platform repo) | Tillerstead LLC (per product.meta.json) | Verification required | Not verified | Required — IP attorney |

## Corrective Actions Required

| Action | Status | Professional Review |
|---|---|---|
| Draft founder-to-company IP assignment | Drafted (framework only) | Required — IP attorney |
| Draft contractor IP assignment template | Not started | Required — IP attorney |
| USPTO trademark search for "Evident Technologies" | Not started | Required — IP attorney |
| USPTO trademark search for "Evident ICU" | Not started | Required — IP attorney |
| Verify domain registrant ownership | Not started | Required |
| Determine ownership of music assets (VLP) | Not started | Required — IP attorney |
| Determine ownership of civic documents | Not started | Required |
| Resolve Tillerstead IP ownership (which entity owns Tillerstead code?) | Not started | Required — IP attorney |

## Sensitive Records (Outside This Repository)

- Executed IP assignment agreements
- Trademark registration documents
- Copyright registration documents
- License agreements (executed)

This repository contains reference identifiers and verification status only.
