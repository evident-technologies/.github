#!/usr/bin/env python3
"""Offline security-control-plane acceptance suite; no GitHub or Cloudflare writes."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
TERRAFORM_VERSION = "1.14.6"
TFLINT_VERSION = "v0.55.0"
ACTIONLINT_VERSION = "v1.7.7"

def run(command, *, cwd=ROOT, env=None, timeout=300):
    print("+", " ".join(str(part) for part in command), flush=True)
    subprocess.run(command, cwd=cwd, env=env, check=True, timeout=timeout)

def main():
    with tempfile.TemporaryDirectory(prefix="evident-security-validation-") as temp:
        temp_path = Path(temp)
        venv = temp_path / "venv"
        run([sys.executable, "-m", "venv", str(venv)])
        python = venv / "bin" / "python"
        pip = venv / "bin" / "pip"
        ruff = venv / "bin" / "ruff"
        pre_commit = venv / "bin" / "pre-commit"
        run([str(pip), "install", "--disable-pip-version-check",
             "pytest==8.3.5", "ruff==0.11.0", "pre-commit==4.2.0"])

        for name in [
            "scripts/security-control-plane.py",
            "scripts/reconcile_visibility.py",
            "scripts/read_repo_guard.py",
            "scripts/reconcile-branch-protection.py",
            "scripts/wrangler_config_lint.py",
            "scripts/install_global_hooks.py",
        ]:
            run([str(python), "-m", "py_compile", name])
        for name in [
            "scripts/register-ephemeral-runner.sh",
            "scripts/setup-commit-signing.sh",
            "scripts/security-check.sh",
        ]:
            run(["bash", "-n", name])

        run([str(python), "scripts/security-control-plane.py", "validate"])
        run([str(python), "scripts/wrangler_config_lint.py"])
        run([str(pre_commit), "validate-config"])
        run([str(python), "-m", "pytest", "-q", "tests"])
        run([
            str(ruff), "check",
            "scripts/security-control-plane.py",
            "scripts/reconcile_visibility.py",
            "scripts/read_repo_guard.py",
            "scripts/reconcile-branch-protection.py",
            "scripts/wrangler_config_lint.py",
            "scripts/install_global_hooks.py",
            "tests",
            "--select", "E4,E7,E9,F",
            "--ignore", "E701,E702",
        ])

        terraform_zip = temp_path / "terraform.zip"
        checksums = temp_path / "terraform_SHA256SUMS"
        base = f"https://releases.hashicorp.com/terraform/{TERRAFORM_VERSION}"
        run(["curl", "-fsSLo", str(terraform_zip), f"{base}/terraform_{TERRAFORM_VERSION}_linux_amd64.zip"])
        run(["curl", "-fsSLo", str(checksums), f"{base}/terraform_{TERRAFORM_VERSION}_SHA256SUMS"])
        expected = next(
            line.split()[0]
            for line in checksums.read_text(encoding="utf-8").splitlines()
            if line.split()[-1] == f"terraform_{TERRAFORM_VERSION}_linux_amd64.zip"
        )
        actual = hashlib.sha256(terraform_zip.read_bytes()).hexdigest()
        if actual != expected:
            raise RuntimeError("Terraform archive checksum verification failed.")
        terraform_bin = temp_path / "terraform-bin"
        terraform_bin.mkdir()
        with zipfile.ZipFile(terraform_zip) as archive:
            archive.extract("terraform", terraform_bin)
        terraform = terraform_bin / "terraform"
        terraform.chmod(0o755)
        run([str(terraform), "fmt", "-check", "-recursive"])
        modules = [
            "terraform/github-public-repository-ruleset",
            "cloudflare/zone-baseline",
            "cloudflare/waf-custom",
        ]
        for module in modules:
            run([str(terraform), "-chdir=" + module, "init", "-backend=false", "-input=false"])
            run([str(terraform), "-chdir=" + module, "validate"])

        go_bin = temp_path / "go-bin"
        go_bin.mkdir()
        env = {**os.environ, "GOBIN": str(go_bin)}
        run(["go", "install", f"github.com/terraform-linters/tflint@{TFLINT_VERSION}"], env=env, timeout=300)
        run(["go", "install", f"github.com/rhysd/actionlint/cmd/actionlint@{ACTIONLINT_VERSION}"], env=env, timeout=300)
        tflint = go_bin / "tflint"
        actionlint = go_bin / "actionlint"
        for module in modules:
            run([str(tflint), "--init"], cwd=ROOT / module, env=env)
            run([str(tflint), "--format", "compact"], cwd=ROOT / module, env=env)
        run([
            str(actionlint),
            ".github/workflows/cloudflare-pages.yml",
            ".github/workflows/cloudflare-workers.yml",
            ".github/workflows/public-source-validation.yml",
        ])
        run([
            "docker", "run", "--rm", "-v", f"{ROOT}:/work",
            "bridgecrew/checkov:3.4.3",
            "--directory", "/work/cloudflare", "--framework", "terraform", "--quiet",
        ], timeout=300)

    print("Evident Security Control Plane acceptance suite: PASS")
    print("No GitHub organization, repository, runner, credential or Cloudflare resources were mutated.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
