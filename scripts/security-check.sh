#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

python3 - <<'PY'
import subprocess, sys
paths = subprocess.run(["git", "ls-files", "-z"], check=True, capture_output=True).stdout.split(b"\0")
bad = [p.decode("utf-8", "replace") for p in paths if p and (
    p.endswith((b".env", b".env.local", b".dev.vars", b".pem", b".p12", b".pfx"))
    or b"/.dev.vars" in p
)]
if bad:
    print("\n".join(bad), file=sys.stderr)
    raise SystemExit("Potential secret-bearing file is tracked.")
PY

if command -v gitleaks >/dev/null 2>&1; then
  gitleaks git --no-banner
else
  echo "NOTICE: gitleaks is not installed; install it locally for full secret scanning." >&2
fi

python3 scripts/security-control-plane.py validate
