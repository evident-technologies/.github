variable "zone_id" {
  description = "Exact existing Cloudflare zone ID. Never discovered or selected implicitly."
  type        = string
}

variable "enabled" {
  description = "Explicit opt-in. Defaults to false; no resources are managed in the default state."
  type        = bool
  default     = false
}

variable "minimum_tls_version" {
  description = "TLS minimum. Keep at 1.2 unless client compatibility review approves 1.3."
  type        = string
  default     = "1.2"
  validation {
    condition     = contains(["1.2", "1.3"], var.minimum_tls_version)
    error_message = "minimum_tls_version must be 1.2 or 1.3."
  }
}
