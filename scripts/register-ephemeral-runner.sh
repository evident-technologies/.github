#!/usr/bin/env bash
set -euo pipefail

# Run only on a disposable, dedicated, non-root runner host.
# RUNNER_URL must match RUNNER_SCOPE: organization URL or repository URL.
: "${RUNNER_URL:?Set RUNNER_URL to an exact GitHub organization or repository URL}"
: "${RUNNER_SCOPE:?Set RUNNER_SCOPE to organization or repository}"
: "${RUNNER_REGISTRATION_TOKEN:?Provide a short-lived registration token through the process environment}"
: "${RUNNER_NAME:?Set a unique runner name}"
: "${RUNNER_HOME:?Set RUNNER_HOME to an isolated runner installation directory}"

if [[ "$EUID" -eq 0 ]]; then echo "Refusing to register or execute a runner as root." >&2; exit 2; fi
if [[ "$RUNNER_SCOPE" == "organization" ]]; then
  : "${RUNNER_OWNER_TYPE:?Set RUNNER_OWNER_TYPE=Organization only after verifying owner type and admin authority}"
  [[ "$RUNNER_OWNER_TYPE" == "Organization" ]] || { echo "Organization registration requires verified Organization owner type." >&2; exit 2; }
  [[ "$RUNNER_URL" =~ ^https://github\.com/[A-Za-z0-9-]+$ ]] || { echo "Organization scope requires an exact https://github.com/ORG URL." >&2; exit 2; }
elif [[ "$RUNNER_SCOPE" == "repository" ]]; then
  [[ "$RUNNER_URL" =~ ^https://github\.com/[A-Za-z0-9-]+/[A-Za-z0-9_.-]+$ ]] || { echo "Repository scope requires an exact https://github.com/OWNER/REPO URL." >&2; exit 2; }
else
  echo "RUNNER_SCOPE must be organization or repository." >&2; exit 2
fi
if [[ "$RUNNER_NAME" =~ [^A-Za-z0-9_.-] ]]; then echo "Invalid runner name." >&2; exit 2; fi
if [[ -e "$RUNNER_HOME/.runner" || -e "$RUNNER_HOME/.credentials" ]]; then
  echo "Runner directory already contains a registration; refusing to overwrite." >&2; exit 2
fi
if [[ ! -x "$RUNNER_HOME/config.sh" || ! -x "$RUNNER_HOME/run.sh" ]]; then
  echo "RUNNER_HOME must contain the verified GitHub Actions runner distribution." >&2; exit 2
fi

cd "$RUNNER_HOME"
# The registration token is passed as an argument to config.sh and is not written to this script.
# Restrict process visibility on the host and never enable shell tracing.
./config.sh --unattended --url "$RUNNER_URL" --token "$RUNNER_REGISTRATION_TOKEN" \
  --name "$RUNNER_NAME" --ephemeral --work _work --labels "evident-ephemeral,linux,x64"
unset RUNNER_REGISTRATION_TOKEN

# GitHub removes an ephemeral runner after it completes one job. The host must be
# destroyed/reimaged by the external lifecycle controller before another trust domain uses it.
exec ./run.sh
