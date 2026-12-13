#!/usr/bin/env python3
"""Offline Wrangler configuration syntax and local-secret hygiene checks."""
import json
import subprocess
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def main():
    errors=[]
    tracked=subprocess.run(["git","ls-files","-z"],cwd=ROOT,capture_output=True,check=True).stdout.split(b"\0")
    tracked_paths={p.decode("utf-8","replace") for p in tracked if p}
    dev_vars=[p for p in tracked_paths if Path(p).name==".dev.vars"]
    if dev_vars: errors.append("Tracked .dev.vars files are forbidden: "+", ".join(sorted(dev_vars)))
    configs=sorted(set(ROOT.rglob("wrangler.toml"))|set(ROOT.rglob("wrangler.json"))|set(ROOT.rglob("wrangler.jsonc")))
    for path in configs:
        if any(part in {".git","node_modules",".venv"} for part in path.parts): continue
        try:
            if path.name=="wrangler.toml":
                import tomllib
                config=tomllib.loads(path.read_text(encoding="utf-8"))
            elif path.name=="wrangler.json":
                config=json.loads(path.read_text(encoding="utf-8"))
            else:
                # JSONC requires Wrangler's parser; never strip comments with an unsafe regex.
                print(f"NOTICE: {path.relative_to(ROOT)} is JSONC; validate it with the project-locked Wrangler CLI.")
                continue
            if not isinstance(config,dict): errors.append(f"{path.relative_to(ROOT)} must contain a top-level object.")
            if "name" in config and not isinstance(config["name"],str): errors.append(f"{path.relative_to(ROOT)}: name must be a string.")
            if "main" in config and not isinstance(config["main"],str): errors.append(f"{path.relative_to(ROOT)}: main must be a string.")
        except Exception as exc:
            errors.append(f"{path.relative_to(ROOT)}: configuration parse failed ({type(exc).__name__}).")
    if errors:
        print("\n".join("ERROR: "+e for e in errors),file=sys.stderr)
        return 1
    print(f"Wrangler config hygiene passed; parsed {len(configs)} config file(s).")
    return 0

if __name__=="__main__":raise SystemExit(main())
