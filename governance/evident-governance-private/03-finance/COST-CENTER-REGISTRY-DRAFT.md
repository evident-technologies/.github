# Cost Center Registry — Draft

```
Status: Drafted
Authority: Not adopted
Legal effect: None
Owner: Devon Tyler Barber, Manager
Approver: Pending
Effective date: Not established
Review date: Pending
Professional review: Required — CPA
Confidentiality: Private Governance
```

## Cost Centers

| Code | Name | Products/Activities |
|---|---|---|
| ICU-100 | Evident ICU | ICU frontend, backend, workers, AI pipeline |
| CHR-200 | Evident Chronicle | Chronology core (separate repo) |
| DSK-300 | Evident Desktop | .NET MAUI desktop client (separate repo) |
| OPS-400 | Evident Ops | Operational tooling, CI, runner governance |
| FND-500 | Evident Foundry/Labs | Research, incubation |
| FAB-550 | Evident Fabrication | CAD, manufacturing governance |
| APD-600 | Approve Pad | AutoHotkey utility |
| CIV-700 | AC Civic Record support | Civic documentation support |
| VLP-800 | VIGIL LANDRY PRICE support | Artist identity support |
| TIL-900 | Tillerstead support | Construction services platform support |
| GNA-000 | Parent G&A | Corporate overhead, legal, accounting, insurance |
| INF-050 | Shared Infrastructure | Shared packages, CI runners, domains |
| ARC-999 | Dormant/Discontinued | Archived ventures |

## Per-Cost-Center Categories

For each cost center, the following categories are tracked:

| Category | Definition |
|---|---|
| Direct revenue | Revenue attributable to this cost center |
| Direct expense | Expenses attributable to this cost center |
| Shared expense | Allocated shared infrastructure and G&A |
| Capital allocation | Investment from capital-allocation policy |
| Founder contribution | Manager time, equipment, or cash contributions |
| Reimbursement | Amounts reimbursed to/from other cost centers |
| Owner distribution | Distributions to owner (per Manager decision) |
| Intercompany charge | Charges between verified separate entities |
| Restricted funding | Grants, restricted donations, investor capital |

## Infrastructure Cost Estimates

| Service | Source-Estimated Cost | Vendor-List-Price Estimate | Actual Invoiced Cost |
|---|---|---|---|
| Fly.io (ICU backend) | $7-10/mo base (per fly.toml) | $5-15/mo at scale (per SCALE.md) | Unknown |
| Supabase | Free tier (per SCALE.md) | $25/mo Pro | Unknown |
| Cloudflare R2 | Free tier 10GB (per SCALE.md) | $0.015/GB/mo | Unknown |
| Sentry | Free tier 5K events (per SCALE.md) | $26/mo Team | Unknown |
| Cloudflare Pages | Free (per deploy manifest) | $20/mo Pro (if needed) | Unknown |
| GitHub Team | $4/user/mo (per GitHub org) | $4/user/mo | Unknown |
| Compute (AceMagic M5) | Owned hardware (per fly.toml) | Electricity only | Unknown |

**Total at scale (source-estimated):** ~$40-60/month
**Actual company expense:** Unknown — requires accounting disclosure

## Status

| Item | State |
|---|---|
| Cost centers defined | Drafted |
| Known infrastructure costs | Source-estimated (not invoiced) |
| Actual monthly costs | Unknown |
| Revenue | Source-configured, not production-verified |
| Accounting system | Not established |
| Allocation method | Proposed — requires CPA review |
