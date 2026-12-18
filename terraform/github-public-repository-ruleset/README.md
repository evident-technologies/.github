# Public repository ruleset (GitHub Free-safe)

This module is intentionally public-repository-only and owner-plan-gated to a verified `free` value. It does not create organization-wide rulesets and does not support private repositories.

## Dry run / validation

`enable_protection` defaults to false. With the default, the module creates no external data lookup and no GitHub resource.

When explicitly enabled, the external data guard performs read-only GitHub API checks for repository visibility, archived status, default branch, branch protection and existing repository rulesets. It fails the plan if any of those reads are unknown or unreadable. It only proposes a resource when the owner plan is explicitly `free`, the repository is public and active, and both existing branch protection and ruleset state are verified empty.

The guard requires an authenticated `gh` CLI identity with read access. Terraform apply requires separately authorized GitHub repository administration. This module never changes existing rulesets or branch protection.

## Activation

1. Verify owner plan and repository ownership outside Terraform.
2. Review the fresh guard result and Terraform plan.
3. Confirm no existing protection/ruleset needs to be preserved or imported.
4. Set `enable_protection = true` for exactly one public repository.
5. Apply only after human approval.

The baseline requires changes through pull requests (zero mandatory approvals to accommodate a single-maintainer workflow), linear history, no force pushes and no deletion. The resource uses `prevent_destroy`; removing it from configuration or setting the enable flag back to false after creation will block destruction. Removal requires a separately reviewed decommission change.

Private repositories on Free are not passed to this module. Use local hooks, secret scanning and reusable CI checks with a skip/audit record instead.
