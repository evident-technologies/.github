# Product and Venture Registry — Draft

```
Status: Drafted
Authority: Not adopted
Legal effect: None
Owner: Devon Tyler Barber, Manager
Approver: Pending
Effective date: Not established
Review date: Pending
Professional review: Required for stage changes
Confidentiality: Private Governance
```

## Ownership Fields

Each product uses separate fields:

| Field | Definition |
|---|---|
| Repository owner | Entity controlling the repository |
| Asserted product owner | Entity asserted in metadata or policy |
| Verified legal owner | Entity confirmed through legal review |
| IP assignment status | Whether executed IP assignment exists |
| Professional review status | Whether attorney has reviewed ownership |

## Registry

| ID | Name | Repository Owner | Asserted Owner | Verified Owner | IP Assignment | Classification | Lifecycle Stage | Repository | Domain | Deploy | Tests |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ICU-100 | Evident ICU | Evident Technologies LLC | Evident Technologies LLC | Verification required | Not verified | Flagship | Private Beta | platform/products/evident-icu | evident-icu.com | CF Pages + Fly.io | 190 |
| CHR-200 | Evident Chronicle | Evident Technologies LLC | Evident Technologies LLC | Verification required | Not verified | Flagship-Adjacent | Prototype | evident-chronicle repo | None | None | Yes |
| DSK-300 | Evident Desktop | Evident Technologies LLC | Evident Technologies LLC | Verification required | Not verified | Flagship-Adjacent | Prototype | evident-desktop repo | None | None | Unknown |
| OPS-400 | Evident Ops | Evident Technologies LLC | Evident Technologies LLC | Verification required | Not verified | Private Internal | Internal Alpha | evident-ops repo | None | None | Unknown |
| FND-500 | Evident Foundry | Evident Technologies LLC | Evident Technologies LLC | Verification required | Not verified | Research/Incubation | Incubation | evident-foundry repo | None | None | Unknown |
| FAB-550 | Evident Fabrication | Evident Technologies LLC | Evident Technologies LLC | Verification required | Not verified | Independent Product | Prototype | evident-fabrication repo | None | None | Unknown |
| APD-600 | Approve Pad | Evident Technologies LLC | Evident Technologies LLC | Verification required | Not verified | Independent Product | Incubation | approve-pad repo | None | None | Unknown |
| CIV-700 | AC Civic Record | Unknown | Unknown | Verification required | Not verified | Independent Product | Prototype | ac-civic-record repo | Unknown | CF Pages | Unknown |
| VLP-800 | VIGIL LANDRY PRICE | Unknown | Unknown | Verification required | Not verified | Public Identity | Prototype | vigil-landry-price repo | Unknown | CF Pages | Unknown |
| SIG-650 | Evident Signal | Unknown | Unknown | Verification required | Not verified | Public Identity | Prototype | evident-signal repo | evident-signal.us | Unknown | Unknown |
| TIL-900 | Tillerstead | Evident Technologies LLC (platform repo) | Tillerstead LLC (per product.meta.json) | Verification required | Not verified | Independent Product | Production | platform/products/tillerstead | tillerstead.com | CF Pages | 4 |
| DSH-350 | Evident Dashboard | Evident Technologies LLC | Evident Technologies LLC | Verification required | Not verified | Private Internal | Internal Alpha | platform/products/evident-dashboard | None | None | 3 |
| SEN-360 | Evident Sentinel | Evident Technologies LLC | Evident Technologies LLC | Verification required | Not verified | Flagship-Adjacent | Prototype | platform/products/evident-sentinel | None | None | 0 |
| HUB-370 | Satellite Hub | Evident Technologies LLC | Evident Technologies LLC | Verification required | Not verified | Flagship-Adjacent | Prototype | platform/products/satellite-hub | None | None | 0 |
| SOC-380 | Evident Social | Evident Technologies LLC | Evident Technologies LLC | Verification required | Not verified | Independent Product | Prototype | platform/products/evident-social | None | CF Worker + Fly.io | 0 |
| GBS-410 | Geneva Bible Study | Evident Technologies LLC | Evident Technologies LLC | Verification required | Not verified | Independent Product | Prototype | satellites repo | None | None | 2 |
| TCH-420 | Touchstone | Evident Technologies LLC | Evident Technologies LLC | Verification required | Not verified | Independent Product | Idea/Prototype | platform/products/touchstone | None | None | 0 |
| VAR-430 | Veils & Revelations | Evident Technologies LLC | Evident Technologies LLC | Verification required | Not verified | Research | Incubation | platform/products/veils-and-revelations | None | None | 471 |
| ETCH-440 | EvidTech.com | Evident Technologies LLC | Evident Technologies LLC | Verification required | Not verified | Parent Company Surface | Production | platform/products/evidtech-com | evidtech.com | CF Pages | 89 |
| FNDH-450 | Founder Hub | Evident Technologies LLC | Evident Technologies LLC | Verification required | Not verified | Public Identity | Production | platform/products/founder-hub | devon-tyler.com | CF Pages | 1 |
| CNB-460 | Cannabis Companion | Unknown | Unknown | Verification required | Not verified | Independent Product | Prototype | satellites repo | None | CF Pages | 0 |
| CCM-470 | Contractor Command | Unknown | Unknown | Verification required | Not verified | Independent Product | Prototype | satellites repo | None | CF Pages | 0 |
| ARC-999 | Sweat Equity Insurance | Evident Technologies LLC | Evident Technologies LLC | Verification required | N/A (dormant) | Dormant | Dormant | _dormant_packages/ | None | None | 0 |

## Metadata Corrections Required

| Product | File | Issue | Proposed Fix |
|---|---|---|---|
| Evident ICU | product.meta.json | `id: "evident-platform"` should be `id: "evident-icu"` | Correct ID |
| Evident ICU | product.meta.json | `name: "Evident Platform"` should be `name: "Evident ICU"` | Correct name |
| Evident ICU | product.meta.json | Description contains "court-grade" (violates publicLanguageDoctrine) | Replace with "custody-aware" |
| Evident ICU | product.meta.json | `status: "live"` should be `status: "private-beta"` | Correct status |

## Unresolved Ownership

| Product | Question |
|---|---|
| AC Civic Record | Company project, founder project, or sponsored? |
| VIGIL LANDRY PRICE | Company identity or founder identity? |
| Evident Signal | Company identity or founder identity? |
| Cannabis Companion | Company product or incubation candidate? |
| Contractor Command | Company product or incubation candidate? |
| Tillerstead | IP ownership: Evident Technologies LLC or Tillerstead LLC? |
