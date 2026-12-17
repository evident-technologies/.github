# Commercial asset and profitability governance

This repository provides public-safe schemas, validation, and review cadence
for commercial portfolio governance. It does not contain customer financial
records, private source, credentials, client rights evidence, or authority to
publish. The private repository owner remains
`Evident-Technologies/evident-ops`.

## Repository records

Every managed repository needs a stable provider ID, immutable node ID, current
owner/name, business purpose, one or more commercial classes, maturity,
maintenance obligation, economic contribution evidence, and a next measurable
objective. Unknown profitability stays `unknown`; estimates and verified
amounts require separate evidence.

Repository transfers and renames are reconciled by provider ID and node ID, not
by the display name. A source revision and provider observation time belong in
the audit receipt.

## Demonstrations and marketing assets

Qualified demonstrations produce reproducible desktop, tablet and mobile
captures from exact source revisions. The asset manifest records the capture
environment, per-variant SHA-256, rights status, approval status, permitted
uses, accessible description and transformation history.

A fictional or synthetic demonstration must not be presented as a completed
client engagement. Generated imagery is not evidence of a delivered result.
Private client assets remain `private` until separately authorized for a named
use.

## Commercial discipline

Before accepting work, record proposed revenue, labor, direct costs, recurring
costs, maintenance obligations and expected contribution. After delivery,
reconcile actual values without disclosing client-confidential detail in
public records.

Qualified customer obligations and independently useful revenue work take
priority over speculative expansion. Research and internal tools remain in
their actual maturity class until separate qualification establishes
commercial availability.

## Review cadence

Weekly review:

1. newly qualified demonstrations;
2. missing or outdated marketing assets;
3. broken public links;
4. reusable improvements;
5. current commercial opportunities;
6. rights and publication blockers.

Monthly review:

1. actual revenue;
2. direct costs;
3. labor;
4. maintenance obligations;
5. contribution.

Scheduling these reviews is a separate authorization. The workflow in this
repository validates submitted records; it does not discover repositories,
activate billing, publish assets, mutate provider settings, or schedule
execution.

## Local validation

```bash
python3 scripts/test-commercial-governance.py
python3 scripts/validate-commercial-governance.py repository-register path/to/private-register.json
python3 scripts/validate-commercial-governance.py asset-manifest path/to/asset-manifest.json
```

The repository register and financial records should remain in the approved
private Ops control repository. Public examples must use synthetic repository
names and contain no provider identifiers, client names, secret names, internal
endpoints or financial data.
