# Per-owner ephemeral runner registration and isolation

## Purpose

The runner control plane is centrally documented, but each GitHub owner remains a separate trust boundary. An organization runner registration is not automatically usable by a personal account or another organization. Do not share a runner registration token, runner group, credentials, filesystem, or working directory across owners.

## Owner inventory

The current 55-repository visibility snapshot spans:
- `devontyler` personal account
- `evident-technologies`
- `tillerstead`
- `evident-signal`

This is visibility, not proof of owner/admin authority. Before registering a runner for an owner, verify that the founder has authority to administer that owner's runner settings and obtain the owner's explicit approval where required.

## Registration classes

| Scope | Registration target | Default execution |
|---|---|---|
| Personal repository | Exact `https://github.com/OWNER/REPO` URL | Repository-scoped runner; one repository only. There is no personal-account-wide runner group. |
| Organization | Exact `https://github.com/ORG` URL | Organization runner in that organization's default runner group |
| Client | Client-approved organization or repository URL | Dedicated client runner identity and host; no shared internal pool |

On GitHub Free, an organization has a default runner group; additional organization-level groups are a Team capability. Configure the default group's repository access to the smallest approved set. Do not depend on Enterprise-only sharing or additional group features. If the plan or runner-group restrictions cannot enforce the required boundary, do not register a shared runner for that workload.

## Registration script

The script `scripts/register-ephemeral-runner.sh` assumes a verified GitHub Actions runner distribution already exists in a dedicated isolated directory. It requires:
- `RUNNER_URL`: exact organization URL or repository URL
- `RUNNER_SCOPE`: `organization` or `repository`
- `RUNNER_OWNER_TYPE=Organization` for organization scope, after independently verifying owner type and administrator authority
- `RUNNER_REGISTRATION_TOKEN`: short-lived token provided through a protected process environment
- `RUNNER_NAME`: unique name
- `RUNNER_HOME`: dedicated runner directory

It refuses root execution, existing runner registration state, ambiguous scope and malformed URLs. Personal-account repositories must use repository scope; organization scope is accepted only when the caller explicitly confirms the owner type as `Organization`. It registers with `--ephemeral`, executes one job, and exits. The token is unset before job execution. The script does not create a runner group, grant repository access, set secrets, or change owner settings.

## Host boundary — required before registration

1. For personal-account repositories, register one repository-scoped runner per repository. For organizations, register a separate organization-scoped runner per approved organization; never treat a personal user account as an organization.
2. Use a disposable VM or dedicated bare-metal host. Do not run a runner on a workstation that contains personal files, legal evidence, private keys, browser profiles, company vaults or production credentials.
3. Use a dedicated unprivileged OS principal per owner and per trust class.
4. Use a fresh runner directory and isolated work directory per job; do not share `_work`, caches, Docker socket, SSH agent, home directory or temporary directory across owners.
5. Block access to host management interfaces, cloud metadata endpoints and internal networks unless the exact job requires them.
6. Keep CI runner credentials empty. Production credentials belong only in a separately authorized deployment job/environment and must never be placed on the CI host.
7. Use ephemeral VMs or destroy/reimage the VM after each job. GitHub's `--ephemeral` unregisters the runner after one job; it does not wipe the host, disk, caches or external services.
8. Disable persistent workspace caches for untrusted jobs. If caches are needed, scope keys and storage per repository and trust class.
9. Keep runner software current through a controlled image pipeline; the registration script does not self-update or install packages.
10. Capture runner identity, owner, repository allowlist, host image digest, isolation test receipt and expiry before admitting any job.
11. Remove provider access first, then deregister the runner and destroy/reimage the host during offboarding.

## Workflow restrictions

- Never schedule a self-hosted runner for `pull_request` events from public repositories or forks.
- Never use `pull_request_target` to check out or execute untrusted code.
- Use GitHub-hosted `ubuntu-24.04` for public PRs, forks and unknown contributors.
- Private runner workflows should be trusted-branch `push` or explicitly dispatched qualification workflows with a fixed ref and exact repository/workflow allowlist.
- Do not let workflow inputs select `runs-on`, runner labels, groups, or physical machine names.
- Do not expose secrets to build/test jobs. Separate build artifacts from deployment.
- A job label is not an isolation boundary. Enforce the boundary in the OS, VM, network, runner-group policy and credential scope.

## Dry-run / validation

```bash
bash -n scripts/register-ephemeral-runner.sh
shellcheck scripts/register-ephemeral-runner.sh
```

No runner token is required for these checks.

## Activation

Only after owner authority, plan capabilities, default-group repository access and host isolation have been verified should an operator generate a short-lived registration token and run the script. Registration alone does not grant a repository access to the runner group. Read back the provider runner and group configuration before admitting workflows.
