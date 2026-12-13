# Cloudflare deployment and zone baseline controls

## Reusable workflows

- `.github/workflows/cloudflare-pages.yml` builds a static artifact without Cloudflare credentials. It validates a TOML Wrangler config, verifies the package lockfile, rejects tracked `.dev.vars`, and uploads only the selected build directory.
- `.github/workflows/cloudflare-workers.yml` installs from a lockfile and runs `wrangler deploy --dry-run` to compile the Worker without deployment.
- Both deploy jobs are disabled unless the caller explicitly sets `enable_deploy: true`.
- Deployment is push-only. Preview is limited to non-default branch pushes. Production is limited to a push to the repository's default branch where GitHub reports the ref protected.
- Preview and production use separate `cloudflare-preview` and `cloudflare-production` environments. Callers must pass Cloudflare credentials explicitly; do not use `secrets: inherit`.
- Tokens must be separately scoped to the exact Cloudflare account/project or zone and the minimum deploy permissions. Build/test jobs never receive the token.

The generic production workflow intentionally fails closed on private GitHub Free repositories whose default branch cannot be protected server-side. Use the existing product-specific, founder-authorized release guard for existing production deployments; do not bypass it by setting an input.

## Package managers

- pnpm: `pnpm install --frozen-lockfile`
- npm: `npm ci` (requires committed `package-lock.json`)
- other package managers are rejected until their lockfile and immutable-install behavior are explicitly implemented and tested.

The Wrangler CLI must be a locked project dependency. The deploy job refuses to use an implicitly downloaded global CLI.

## Wrangler and local secret hygiene

- Wrangler configuration must be TOML and parse successfully.
- Pages configuration must declare `name` and `pages_build_output_dir`.
- Workers configuration must declare `name`, `main`, and both `env.preview` and `env.production`.
- A tracked `.dev.vars` file is forbidden. Local `.dev.vars` files must never be included in the uploaded Pages artifact.
- Pages configuration is validated offline; Workers use Wrangler's documented `--dry-run` build path before deployment. No Cloudflare API mutation occurs in the validation job.

## Terraform scope

The zone baseline module manages only:
- `ssl = strict`
- `always_use_https = on`
- `min_tls_version = 1.2` (or an explicitly reviewed 1.3)

The custom WAF module manages only explicitly supplied rules in `http_request_firewall_custom`. Both modules default to `enabled = false`, and managed resources use `prevent_destroy = true`.

No DNS, Access, HSTS, Workers, Pages, route, binding, secret or account resource is declared in these modules. Terraform cannot apply `ignore_changes` to resources it does not manage; adding fake `ignore_changes` declarations would not protect external resources. The actual guard is a strict resource allowlist and CI test that rejects out-of-scope resource types. Do not import unrelated Cloudflare resources into these module states.

## Dry-run / validation

```bash
terraform -chdir=cloudflare/zone-baseline init -backend=false
terraform -chdir=cloudflare/zone-baseline validate
terraform -chdir=cloudflare/waf-custom init -backend=false
terraform -chdir=cloudflare/waf-custom validate
```

No account ID, API token or live zone is required for static validation.

## Activation

1. Verify the exact zone and current settings independently.
2. Import existing settings before managing them; never create duplicate ownership of an existing setting.
3. Review a Terraform plan showing only the three declared zone settings and/or explicitly reviewed custom WAF rules.
4. Confirm rollback values and service compatibility.
5. Obtain explicit human approval before apply.

`prevent_destroy` intentionally blocks normal removal. Decommissioning a managed setting requires a separate reviewed change that explicitly addresses the lifecycle guard.
