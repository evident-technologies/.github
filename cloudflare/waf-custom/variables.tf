variable "zone_id" {
  description = "Exact existing Cloudflare zone ID."
  type        = string
}

variable "enabled" {
  description = "Explicit opt-in. Defaults to false."
  type        = bool
  default     = false
}

variable "rules" {
  description = "Explicitly reviewed custom firewall rules. No defaults are created."
  type = list(object({
    ref         = string
    description = string
    expression  = string
    action      = string
    enabled     = optional(bool, true)
  }))
  default = []
  validation {
    condition = alltrue([
      for rule in var.rules : contains(
        ["block", "challenge", "managed_challenge", "js_challenge", "log", "skip"],
        rule.action
      )
    ])
    error_message = "Unsupported custom firewall action."
  }
}
