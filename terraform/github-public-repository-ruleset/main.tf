provider "github" {
  owner = var.owner
}

data "external" "repository_guard" {
  count   = var.enable_protection ? 1 : 0
  program = ["python3", "${path.module}/../../scripts/read_repo_guard.py"]

  query = {
    repository = "${var.owner}/${var.repository}"
    branch     = ""
  }
}

locals {
  guard = var.enable_protection ? data.external.repository_guard[0].result : {
    owner_type       = "not-checked"
    visibility       = "not-checked"
    archived         = "unknown"
    protection_state = "not-checked"
    ruleset_state    = "not-checked"
    default_branch   = ""
  }

  eligible = (
    var.enable_protection &&
    var.owner_plan == "free" &&
    local.guard.owner_type == "Organization" &&
    local.guard.visibility == "public" &&
    local.guard.archived == "false" &&
    local.guard.protection_state == "empty" &&
    local.guard.ruleset_state == "empty"
  )

  decision = !var.enable_protection ? "disabled-no-mutation" : var.owner_plan != "free" ? "skipped-owner-plan-not-verified-free" : local.guard.owner_type != "Organization" ? "skipped-owner-is-not-organization" : local.guard.visibility != "public" ? "skipped-not-public" : local.guard.archived != "false" ? "skipped-archived-or-unknown" : local.guard.protection_state != "empty" ? "skipped-existing-or-unknown-branch-protection" : local.guard.ruleset_state != "empty" ? "skipped-existing-or-unknown-ruleset" : "eligible-for-reviewed-apply"
}

resource "github_repository_ruleset" "public_default_branch" {
  count       = local.eligible ? 1 : 0
  name        = var.ruleset_name
  repository  = var.repository
  target      = "branch"
  enforcement = "active"

  conditions {
    ref_name {
      include = ["~DEFAULT_BRANCH"]
      exclude = []
    }
  }

  rules {
    deletion                = true
    non_fast_forward        = true
    required_linear_history = true

    pull_request {
      required_approving_review_count = 0
      dismiss_stale_reviews_on_push   = true
      require_code_owner_review       = false
      require_last_push_approval      = false
    }
  }

  lifecycle {
    prevent_destroy = true
  }
}

output "decision" {
  value = local.decision
}

output "verified_repository_state" {
  value = local.guard
}
