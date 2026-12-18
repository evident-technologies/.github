# Risk and Insurance Register — Draft

```
Status: Drafted
Authority: Not adopted
Legal effect: None
Owner: Devon Tyler Barber, Manager
Approver: Pending
Effective date: Not established
Review date: Pending
Professional review: Required — insurance professional
Confidentiality: Private Governance
```

## Risk Register

| Risk | Severity | Status | Mitigation |
|---|---|---|---|
| Personal-domain dependency for institutional traffic | High | Verified | Migrate workers to ops.evidtech.com (proposed, not provisioned) |
| devon-tyler.online domain purpose unresolved | Medium | Unresolved | Manager decision required |
| Deploy manifest incomplete (4 of 29 targets) | Medium | Verified | Add all deploy targets to manifest |
| Branch hygiene regression (214 branches) | Medium | Verified | Branch cleanup per REPO-ROUTING.md |
| CNAME conflict in evidtech-com | Medium | Verified | Reconcile dist/CNAME vs public/CNAME |
| ICU metadata violations (court-grade, wrong ID/status) | Low | Verified | Correct product.meta.json |
| ICU missing IDENTITY.md | Low | Verified | Create corrected IDENTITY.md |
| REVENUE_PATH.md stale | Low | Verified | Add supersession notice |
| No verified end-to-end payment flow | Medium | Verified | Verify Stripe production transaction before claiming "live" |
| Entity verification (both LLCs) | High | Verification required | Business attorney review |
| IP assignment not verified | High | Verification required | IP attorney review |
| Tax classification unknown | Medium | Verification required | CPA review |
| Banking separation unknown | Medium | Verification required | Manager disclosure + CPA |
| Insurance unknown | Medium | Verification required | Insurance professional |
| Tillerstead relationship undocumented | Medium | Verification required | Business attorney review |

## Insurance Register

| Coverage Type | Status | Professional Review |
|---|---|---|
| General liability | Unknown | Insurance professional |
| Professional liability (E&O) | Unknown | Insurance professional |
| Cyber liability | Unknown | Insurance professional |
| Workers compensation | Unknown (no employees identified) | Not applicable until hiring |

## Sensitive Records (Outside This Repository)

- Insurance policy numbers
- Claims records
- Coverage documents with personal information

This repository contains risk inventory and framework only.
