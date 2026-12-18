#!/usr/bin/env python3
"""Install a portable Git global hooksPath without silently replacing an existing path."""
import argparse
import subprocess
import sys
from pathlib import Path

HOOK='''#!/bin/sh
set -eu
if ! command -v pre-commit >/dev/null 2>&1; then
  echo "Evident security hooks: pre-commit is required; install it before committing." >&2
  exit 1
fi
pre-commit run --hook-stage pre-commit
'''

def git_config(*args):
    return subprocess.run(["git","config",*args],text=True,capture_output=True)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--replace-existing",action="store_true",help="Explicitly replace an existing global core.hooksPath.")
    args=parser.parse_args()
    home=Path.home()
    hooks=home/".config"/"evident"/"git-hooks"
    hooks.mkdir(parents=True,exist_ok=True)
    hook=hooks/"pre-commit"
    if hook.exists() and hook.read_text(encoding="utf-8")!=HOOK:
        print(f"Refusing to overwrite existing hook: {hook}",file=sys.stderr);return 2
    current=git_config("--global","--get","core.hooksPath")
    existing=current.stdout.strip() if current.returncode==0 else ""
    target=hooks.as_posix()
    if existing and existing != target and not args.replace_existing:
        print(f"Existing global core.hooksPath is {existing!r}; refusing to replace it. Review it, then rerun with --replace-existing if intended.",file=sys.stderr)
        return 2
    hook.write_text(HOOK,encoding="utf-8")
    try: hook.chmod(0o755)
    except OSError: pass
    subprocess.run(["git","config","--global","core.hooksPath",target],check=True)
    print(f"Installed global hooksPath: {target}")
    print("Each repository must contain .pre-commit-config.yaml and have pre-commit installed.")
    return 0

if __name__=="__main__":raise SystemExit(main())
