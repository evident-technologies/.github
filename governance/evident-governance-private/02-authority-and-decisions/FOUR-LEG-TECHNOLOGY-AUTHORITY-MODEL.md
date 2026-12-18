# Wave 0 Authority Model

**Status:** Proposed governance import packet; not yet canonical.

The final canonical authority belongs in:

`evident-technologies/evident-governance-private`

The files in this convergence branch are a reviewable transfer packet only.

## Four operating repositories

### `platform`

Owns:

- Evident ICU;
- Evidence Kernel;
- provenance and integrity contracts;
- custody-aware state;
- deterministic evidence exports;
- evidence-domain packages;
- synthetic evidence fixtures.

Does not own:

- client websites;
- general deployment infrastructure;
- private corporate governance;
- another LLC's source or secrets.

### `evident-foundry`

Owns:

- reusable website packages;
- design tokens;
- UI components;
- content contracts;
- accessibility contracts;
- site templates;
- preview adapters;
- managed digital-asset tooling;
- bounded public applications.

Does not own:

- private evidence;
- Evident ICU case data;
- deployment secrets;
- another entity's canonical production repository.

### `evident-ops`

Owns:

- CI implementation;
- runner registration;
- runner trust classification;
- deployment adapters;
- observability;
- backup procedures;
- release controls;
- incident procedures;
- rollback tooling.

Does not own:

- product domain logic;
- legal authority records;
- customer evidence;
- public marketing content.

### `evident-governance-private`

Owns:

- repository registry;
- product identity records;
- legal-entity ownership records;
- intercompany technical-management authority;
- client authorization schemas;
- package ownership;
- capability truth;
- migration and archive approvals.

It is not:

- a secret store;
- an evidence vault;
- a deployment target;
- a replacement for signed legal or accounting records.

## `.github`

The `.github` repository is retained as a thin GitHub-required control surface.

Permitted:

- organization profile;
- contribution templates;
- security templates;
- reusable workflow entrypoints;
- policy defaults.

Prohibited:

- product source;
- private evidence;
- private legal facts;
- customer records;
- secret values;
- operational topology not suitable for organization-wide exposure.

## Approval hierarchy

Inspection does not authorize editing.

Editing does not authorize staging.

Staging does not authorize committing.

Committing does not authorize pushing.

Pushing does not authorize opening a pull request.

A pull request does not authorize merging.

Merging does not authorize deployment.

Deployment does not authorize DNS, secret, database or production-data changes.
