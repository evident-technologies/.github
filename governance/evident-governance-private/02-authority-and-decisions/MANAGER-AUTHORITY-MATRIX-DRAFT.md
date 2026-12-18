# Manager Authority Matrix — Draft

```
Status: Drafted
Authority: Not adopted
Legal effect: None
Owner: Devon Tyler Barber, Manager
Approver: Pending
Effective date: Not established
Review date: Pending
Professional review: Required — business attorney
Confidentiality: Private Governance
```

## Purpose

Define decision classes, approving authority, evidence required, and
professional review requirements. Extends the existing
`docs/company/governance/ROLE_AUTHORITY_MATRIX.md` in the platform repo.

## Decision Classes

| Decision Class | Approver | Professional Review | Dollar Threshold | Evidence Required | Record Location |
|---|---|---|---|---|---|
| Routine operating decision | Manager | None | <$100 | Commit message | Git history |
| Budgeted product decision | Manager | None | Within approved budget | Budget line item | Product budget doc |
| Unbudgeted expenditure | Manager | None | $100-$1,000 | Written rationale | This repository |
| Material contract | Manager | Business attorney | Any amount | Contract review | Restricted legal |
| Related-party transaction | Manager | Business attorney | Any amount | Disclosure + terms | Restricted legal |
| New venture authorization | Manager | None initially | Per venture policy | Venture proposal | This repository |
| Product shutdown | Manager | None | N/A | Shutdown plan | This repository |
| IP license | Manager | IP attorney | Any amount | License terms | Restricted legal |
| Asset sale | Manager | Business attorney | >$5,000 | Valuation + terms | Restricted legal |
| Equity transaction | Manager | Securities attorney | Any amount | Securities review | Restricted legal |
| Debt transaction | Manager | Business attorney | >$1,000 | Loan terms | Restricted legal |
| Subsidiary formation | Manager | Business attorney + CPA | Any amount | Formation analysis | Restricted legal |
| Tax election | Manager | CPA/tax attorney | N/A | Tax analysis | Restricted legal |
| Investor solicitation | Manager | Securities attorney | Any amount | Offering docs | Restricted legal |
| Regulatory filing | Manager | Attorney/CPA | Per requirement | Filing prep | Restricted legal |
| Production deploy | Manager | None | N/A | Deploy manifest + health | Git + deploy records |

## Existing Role Definitions

See `docs/company/governance/ROLE_AUTHORITY_MATRIX.md` in the platform repo
for role definitions (Owner, Contractor, Employee, Advisor, Reviewer,
Referral Partner, Regional Operator, Stewardship Recipient).

## Spending Authority

| Threshold | Approval Required |
|---|---|
| <$100 | Manager (routine) |
| $100-$1,000 | Manager (documented rationale) |
| $1,000-$5,000 | Manager (written approval) |
| >$5,000 | Manager + professional review (if applicable) |

## Emergency Authority

The Manager may reallocate funds in emergency situations with documented
rationale. Emergency reallocation must be reviewed at the next quarterly
governance review.
