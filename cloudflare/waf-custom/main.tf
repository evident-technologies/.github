resource "cloudflare_ruleset" "custom_firewall" {
  count       = var.enabled && length(var.rules) > 0 ? 1 : 0
  zone_id     = var.zone_id
  name        = "Evident managed custom firewall rules"
  description = "Only explicit custom rules approved in version control."
  kind        = "zone"
  phase       = "http_request_firewall_custom"

  rules = [
    for rule in var.rules : {
      ref         = rule.ref
      description = rule.description
      expression  = rule.expression
      action      = rule.action
      enabled     = rule.enabled
    }
  ]

  lifecycle {
    prevent_destroy = true
  }
}

output "decision" {
  value = !var.enabled ? "disabled-no-mutation" : length(var.rules) == 0 ? "enabled-but-no-rules-no-mutation" : "explicit-custom-rules-reviewed-before-apply"
}
