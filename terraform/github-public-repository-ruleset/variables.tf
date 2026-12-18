variable "owner" {
  description = "Exact repository owner. The provider is scoped to this owner."
  type        = string
}

variable "repository" {
  description = "Repository name only, without owner prefix."
  type        = string
}

variable "owner_plan" {
  description = "Verified owner plan. Only Free is admitted by this conservative module."
  type        = string
  default     = "unknown"
  validation {
    condition     = contains(["free", "pro", "team", "enterprise", "unknown"], var.owner_plan)
    error_message = "Use free, pro, team, enterprise or unknown."
  }
}

variable "enable_protection" {
  description = "Explicit activation switch. Defaults to false; no API writes occur during validation."
  type        = bool
  default     = false
}

variable "ruleset_name" {
  type    = string
  default = "evident-public-default-branch-baseline"
}
