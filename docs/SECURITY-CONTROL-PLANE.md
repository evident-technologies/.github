# Evident Security Control Plane

## Authority model

This implementation extends the existing `.github` governance repository. It does not create a competing CI/CD authority.

- **`.github`** owns reusable workflow mechanisms, common developer checks, GitHub policy validation, the visibility snapshot and reconciliation tooling.
- **Evident Runtime** remains authoritative for runner identities, runner pools, repository admission, placement and provider access requirements. Its live source is `evident-technologies/evident-runtime/inventory/repository-runner-admission.json`.
- **Evident Ops** remains the operator/observation and recovery plane. It does not inherit product deployment credentials.
- **Product repositories** retain application build commands, product-specific release acceptance, deployment targets and existing release authorization.
- **Cloudflare** remains provider-side source of truth for zones, Pages projects, Workers, DNS, Access and secrets.

The security registry and 55-repository snapshot are evidence and policy inputs; neither grants execution, organization ownership or deployment permission.

## 55-repository visibility snapshot

The public file `inventory/visibility-snapshot-2026-12-12.json` contains aggregate counts only: 55 repositories, 6 public, 49 private and 5 archived. Exact repository names, per-owner counts, permissions and protection observations are intentionally kept out of this public governance repository. Store the complete 55-row snapshot in private, founder-authorized storage and pass its path to the reconciliation script at runtime.

The aggregate is a dated visibility observation, not a live guarantee. Visibility and membership do not prove that the user is an owner or administrator of an organization. The plan is recorded as Free for `evident-technologies` per the current implementation constraint; other owner plans remain unknown until verified.

Every row in the private input must deliberately start with `existing_protection_state: not-probed` until live branch and ruleset reads are completed. No branch protection or ruleset state may be inferred from repository visibility.

## GitHub Free plan policy

- Do not create organization-wide rulesets on Free.
- Repository rulesets are permitted on public repositories with GitHub Free / Free for organizations.
- Repository rulesets on private repositories require Pro, Team or Enterprise.
- This PR removes the organization-ruleset Terraform module. The only Terraform ruleset module is `terraform/github-public-repository-ruleset`.
- Private repositories on a verified Free plan receive local pre-commit checks, reusable CI validation and an explicit `private-free-ci-only` audit decision. They are never sent to the ruleset module.
- Owner plans other than the verified target organization's Free plan are `unknown`; the reconciler does not infer them.

References: GitHub's current ruleset eligibility and repository rules documentation: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets

## Read-only inventory reconciliation

The reconciliation script joins:
1. the 55-repository visibility snapshot;
2. the authoritative Runtime repository admission JSON; and
3. live GitHub repository metadata, default-branch protection and repository ruleset reads when `--live` is supplied.

Both the complete visibility snapshot and the authoritative Runtime admission file are deliberately passed as private inputs rather than committed into this public repository. This avoids exposing private repository names and avoids a second source of truth.

### Dry-run / report-only

First download the authoritative Runtime file using an authenticated read-only GitHub CLI session:

```bash
gh api repos/evident-technologies/evident-runtime/contents/inventory/repository-runner-admission.json --jq .content | base64 -d > /tmp/repository-runner-admission.json
```

Snapshot-only matrix (does not claim protection is empty):

```bash
python3 scripts/reconcile_visibility.py \
  --visibility-snapshot /private/path/evident-visibility-snapshot.json \
  --runtime-admission /tmp/repository-runner-admission.json \
  --json-out /tmp/evident-security-matrix.json \
  --markdown-out /tmp/evident-security-matrix.md
```

Live read-only verification (requires `gh auth status` and repository read access):

```bash
python3 scripts/reconcile_visibility.py \
  --visibility-snapshot /private/path/evident-visibility-snapshot.json \
  --runtime-admission /tmp/repository-runner-admission.json \
  --live \
  --json-out /tmp/evident-security-matrix-live.json \
  --markdown-out /tmp/evident-security-matrix-live.md
```

The live mode queries each repository's metadata, default branch protection and repository rulesets. HTTP 404 for branch protection means no branch protection was returned; 403, timeout, malformed response or any other unreadable state is `unknown` and fails closed. Existing protection/rulesets, stale snapshot metadata, archived repositories, missing Runtime admission or unverified owner plans are never eligible for automated ruleset creation.

The script writes deterministic, sorted JSON and Markdown reports. It never changes GitHub, Runtime, runner groups, Cloudflare or credentials. Do not commit live reports; they contain operational metadata.

## Safe public-repository Terraform ruleset

`terraform/github-public-repository-ruleset` is the only ruleset module. It requires:
- `enable_protection = true` (default false);
- `owner_plan = "free"` explicitly;
- live repository visibility verified as public;
- repository not archived;
- default branch protection verified empty;
- repository ruleset inventory verified empty.

The module uses a read-only Terraform external data guard that calls `gh api`. An unreadable response fails the plan. If protection or any ruleset already exists, resource count remains zero and the module reports a skip decision. It never imports, updates, replaces or deletes existing protection. The resource has `prevent_destroy = true`.

No organization-wide ruleset resource is present. Do not use this module for private repositories or for owners whose plan is unknown.

The optional branch-protection fallback in `scripts/reconcile-branch-protection.py` is also public-only. Its apply mode requires `--owner-plan free`, public and non-archived repository metadata, an existing branch, an empty repository-ruleset inventory, a verified HTTP 404 for branch protection, repository-admin permission, and a non-empty `--authorization-reference`. Private repositories, existing policies and unknown API states are skipped or refused. The script never overwrites existing protection.

## Private Free repositories: CI-only guardrails

- `.pre-commit-config.yaml` runs Gitleaks, TruffleHog and Wrangler configuration hygiene checks.
- `scripts/install_global_hooks.py` installs a global `core.hooksPath` only when it will not silently replace an existing hook path.
- `scripts/setup-commit-signing.sh` configures SSH or OpenPGP commit signing and `commit.gpgsign=true`; key creation and GitHub key registration remain explicit human steps.
- Reusable central CI workflows run on GitHub-hosted runners by default.
- The reconciliation report records each private Free repository as `private-free-ci-only`; no Terraform ruleset apply is attempted.

Install and activate the hooks explicitly:

```bash
python3 -m pip install --user pre-commit
python3 scripts/install_global_hooks.py
```

The installer preserves an existing global `core.hooksPath` unless `--replace-existing` is explicitly supplied. TruffleHog must also be installed locally; install it from the official release and verify its checksum signature. To enable commit signing after selecting an existing key:

```bash
SIGNING_FORMAT=ssh SIGNING_KEY="$HOME/.ssh/id_ed25519.pub" bash scripts/setup-commit-signing.sh
```

For OpenPGP, set `SIGNING_FORMAT=openpgp` and `SIGNING_KEY` to an existing secret-key ID. The helper never generates, exports or uploads private keys.

Local hooks are a developer-side guard, not a server-side access control. They can be bypassed; CI checks and review remain necessary.

## Per-owner runner isolation

See [Runner Owner Isolation](RUNNER-OWNER-ISOLATION.md).

The snapshot covers four owner namespaces, but runner registrations and groups are scoped to each personal account or organization. Do not assume a runner registered to `evident-technologies` can serve `devontyler`, `tillerstead`, `evident-signal` or client organizations.

GitHub Free organizations have a default runner group; additional organization-level groups are a Team capability. The default group must be restricted to the smallest approved repository set. Public repositories and public forks never use self-hosted runners. Client projects require a dedicated owner-approved runner and isolated host; no client is pre-authorized.

The registration script requires explicit `RUNNER_SCOPE=repository` for personal-account repositories or `RUNNER_SCOPE=organization` plus `RUNNER_OWNER_TYPE=Organization` for organization registration. It uses ephemeral runner registration but does not wipe the host. Ephemeral unregistering is not VM/disk isolation. Destroy or reimage the host after every job.

## Cloudflare scope

See [Cloudflare Controls](../cloudflare/README.md).

The zone baseline manages only:
- SSL/TLS Full (strict);
- Always Use HTTPS;
- TLS 1.2 minimum (TLS 1.3 only after compatibility review).

The custom WAF module accepts explicit reviewed custom firewall rules only. Both modules default to `enabled = false`, and managed resources use `prevent_destroy = true`.

No DNS, Access, HSTS, Workers, Pages, route, binding or secret resources are declared. Terraform's `ignore_changes` applies only to attributes of resources Terraform manages; it cannot safeguard resources that are not in the module or state. The stronger control is to exclude those resource types entirely and test that the module stays within its allowlist.

## Reusable Pages and Workers workflows

- `.github/workflows/cloudflare-pages.yml` builds a static artifact without Cloudflare credentials.
- `.github/workflows/cloudflare-workers.yml` uses Wrangler's documented `--dry-run` compile step before any deployment.
- Both require a project-locked Wrangler dependency and immutable package installation: pnpm uses `--frozen-lockfile`; npm uses `npm ci`.
- Both reject tracked `.dev.vars`; Pages uploads only the configured static build directory.
- Deploy jobs default to `enable_deploy: false`, require an explicit opt-in, run only on trusted owner push events, separate `cloudflare-preview` and `cloudflare-production` environments, and restrict production to the protected repository default branch.
- Build jobs receive no Cloudflare token. Deploy tokens are passed explicitly and must be scoped to the exact account/project and environment.
- The existing product-specific Pages release workflow and Runtime release guards remain authoritative; this PR does not migrate existing production callers or change their runner identities.

## PR validation

The PR workflow performs no GitHub or Cloudflare writes. It runs:
- Python compilation, pytest and Ruff;
- registry and visibility snapshot validation;
- Terraform fmt/init/validate;
- TFLint;
- Checkov on the Cloudflare modules;
- actionlint on the new workflow files;
- assertions that deployments and Terraform modules remain disabled by default.

No GitHub API token or Cloudflare API token is passed to validation jobs. Terraform validation does not run an apply or evaluate the external GitHub guard.

## Activation steps — separate from validation

1. Review PR #39 and obtain approval.
2. Confirm the current GitHub plan for each owner namespace and the actual administrator role for every organization.
3. Refresh the 55-repository snapshot and retrieve the current Runtime admission file.
4. Run live read-only reconciliation and resolve all stale, protected or unknown states.
5. Keep private Free repositories CI-only.
6. For a public candidate, review one exact Terraform plan; activate one repository at a time.
7. Verify runner-group repository access and owner isolation before admitting any self-hosted job.
8. Verify the Cloudflare zone/project and token scope separately; only then promote an individual environment.
9. Record an approval and rollback receipt for every activation.

## Rollback

- Ruleset: the module's `prevent_destroy` intentionally blocks ordinary destroy. A separately reviewed decommission change must explicitly address that lifecycle guard; do not toggle the enable flag and expect silent deletion.
- Cloudflare settings and custom WAF: capture previous provider values before activation. `prevent_destroy` blocks accidental removal. Decommission only through a separately reviewed lifecycle change.
- Runner: remove repository/workflow access first, stop scheduling, revoke/deregister the runner, then destroy or reimage the host.
- Credentials: rotate only when exposure or a separately approved credential change requires it; never rotate production credentials as generic rollback.
