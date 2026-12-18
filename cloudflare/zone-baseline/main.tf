locals {
  zone_settings = {
    ssl              = "strict"
    always_use_https = "on"
    min_tls_version  = var.minimum_tls_version
  }
}

resource "cloudflare_zone_setting" "baseline" {
  for_each   = var.enabled ? local.zone_settings : {}
  zone_id    = var.zone_id
  setting_id = each.key
  value      = each.value

  lifecycle {
    prevent_destroy = true
  }
}

output "managed_setting_ids" {
  value = keys(cloudflare_zone_setting.baseline)
}

output "scope" {
  value = "Only ssl, always_use_https and min_tls_version. No DNS, Access, HSTS, Workers, Pages or bindings are managed."
}
