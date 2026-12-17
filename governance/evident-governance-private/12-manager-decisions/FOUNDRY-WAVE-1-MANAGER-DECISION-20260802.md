# Foundry Wave 1 Manager Decision

Decision ID: FOUNDRY-WAVE-1-20260802
Date: 2026-08-02
Decision class: Technical repository routing and research-incubation boundary
Requestor: Devon Tyler Barber, Manager
Manager: Devon Tyler Barber, Manager, Evident Technologies LLC
Confidentiality: Private Governance
Status: MANAGER APPROVED — ADOPTION EFFECTIVE ONLY WHEN MERGED TO MAIN.
Professional review: N/A for this technical repository-routing decision
Effective date: Adoption effective only when this record is merged to `main`
Review date: Before Evident Foundry PR #12 is marked ready for review
Superseded record: None; this decision narrows and advances the identified
registry conditions for the exact pinned revisions below

## Purpose

Authorize the Foundry portion of the intended four-repository convergence for
five inspected legacy source repositories. This decision is limited to the
exact source revisions and destination paths listed below.

The decision authorizes governance drafting, destination remediation,
exact-path commits, normal review-branch pushes, draft pull-request creation or
updates, and a disposable dependency-validation lane. It does not authorize a
merge or deployment.

## Approved source routing

| Source repository | Pinned source HEAD | Approved destination path | Decision |
| --- | --- | --- | --- |
| `evident-technologies/materio-stewardship` | `9728cbc3e556354a100d2c3574a04f184b153164` | `evident-technologies/evident-foundry:research/stewardship/` | Advance from the prior Wave 5 schedule into the current Foundry convergence. The inspected source is a one-file research boundary and is not an operating production product. |
| `evident-technologies/evident-signal-cultural-systems-framework` | `33a9507598e95169dbb3cd679100e550f55ff91f` | `evident-technologies/evident-foundry:research/cultural-systems/` | Import generic, non-artist research framework content only. Exclude `artist-instances/vigil/**` in full. |
| `evident-technologies/evident-labs-private` | `3c1022749bdd979f6affa97a1440285252661849` | `evident-technologies/evident-foundry:incubation/software/` | Resolve prior manual-review status in favor of research-only software incubation in Foundry. |
| `evident-technologies/continuity-foundry` | `4a5da7421f6c4f8aec107cc0ca16ee9edbcaebab` | `evident-technologies/evident-foundry:incubation/regulated/` | Reaffirm the previously proposed Foundry destination. |
| `evident-technologies/evident-fabrication` | `1e11d7cf2f4eb2aec5e00937664f5bffc7296dfd` | `evident-technologies/evident-foundry:fabrication/` | Reaffirm the history-preserving Foundry destination. |

## Boundary conditions

All five destinations remain research or incubation surfaces. No production
capability, deployment status, release status, public-service status, or
production-readiness claim is inherited from a source repository.

The `evident-labs-private` destination must not contain evidence, legal-client
material, production credentials, or automatic deployment. It must not present
incubated software as production-ready. Later transfer to `platform` requires a
separate maturity, acceptance, and authority gate.

For Cultural Systems, Foundry may hold only generic framework content. The
complete `artist-instances/vigil/**` lane remains outside Foundry. This decision
does not transfer artist identity, catalog rights, branding, private doctrine,
public-site authority, deployment authority, or any Evident Signal production
surface.

No private evidence, legal-client data, customer records, identity documents,
banking or tax originals, credentials, or secret values are authorized for
transfer by this decision.

## Prior-condition disposition

For these exact revisions only, this decision:

- advances `materio-stewardship` from the prior Wave 5 schedule to the current
  Foundry convergence;
- resolves the `evident-labs-private` manual-review routing condition in favor
  of `evident-foundry/incubation/software/`;
- narrows the former Cultural Systems destination-first hold so generic
  framework content may enter Foundry while `artist-instances/vigil/**` and all
  artist or Evident Signal production authority remain excluded; and
- reaffirms the existing Foundry routing for `continuity-foundry` and
  `evident-fabrication`.

This record does not adopt or merge the unmerged
`docs/four-repo-convergence-20260731` branch.

## Review and rollback requirements

- Evident Foundry PR #12 must remain draft until this decision is adopted on
  governance `main` and destination validation is complete.
- Remote-reviewable source inventories, exclusions, hashes, adaptations, and
  rollback instructions must be committed to the destination review branch.
- Fabrication dependency validation must run in a disposable lane against the
  exact revised destination head.
- Source repositories remain unchanged and unarchived through review.
- Before governance merge, rollback is closure of the draft governance PR and
  deletion of its review branch after preserving the review record.
- After governance merge, rollback requires a reviewed revert of the adopted
  governance commit; it does not itself roll back destination content.
- Any destination rollback requires separate authorization and source-specific
  instructions. The Fabrication subtree merge requires mainline parent 1.

## Explicit non-authorization

This decision does not authorize:

- merging either the governance PR or Evident Foundry PR #12;
- marking Evident Foundry PR #12 ready for review;
- repository archival or source deletion;
- deployment, release, or production changes;
- secret, environment, DNS, database, or branch-protection changes;
- force pushing, rebasing, squashing, amending, or other history rewriting.

## Evidence reviewed

- Exact source repositories and pinned HEADs listed above.
- `02-authority-and-decisions/REPOSITORY-AUTHORITY-REGISTRY.tsv`.
- `02-authority-and-decisions/FIVE-REPOSITORY-OPERATING-CONTRACT.md`.
- `02-authority-and-decisions/THREE-ORGANIZATION-FEDERATION-AUTHORITY.md`.
- `06-contracts-and-relationships/INTERCOMPANY-TECHNOLOGY-MANAGEMENT-BOUNDARIES.md`.
- Evident Foundry PR #12 and its independent read-only review findings.

## Approval

Approved by written manager authorization:

Devon Tyler Barber
Manager, Evident Technologies LLC
2026-08-02
