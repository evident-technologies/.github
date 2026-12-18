#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
command -v gh >/dev/null || { echo 'Install GitHub CLI and authenticate with access to evidtech.com.' >&2; exit 1; }
repo=Evident-Technologies/evidtech.com
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
for entry in 'corporate-seal.webp:110cfa11ef6f8c2f27eb8ecf0e3ff59c70a2d6d8' 'corporate-shield.webp:887febdbbfbf868b5719701ba6b388fe5cfcfb9f' 'corporate-shield.png:494ae08e084c96563faccc81810974ba5eb8b56c'; do
  name=${entry%%:*}; sha=${entry#*:}
  gh api "repos/$repo/git/blobs/$sha" --jq .content | base64 -d > "$stage/$name"
  test "$(git hash-object "$stage/$name")" = "$sha" || { echo "Hash mismatch: $name" >&2; exit 1; }
done
for name in corporate-seal.webp corporate-shield.webp corporate-shield.png; do
  if [[ -e "$name" ]]; then cmp "$name" "$stage/$name"; fi
done
cp "$stage"/* .
sha256sum corporate-seal.webp corporate-shield.webp corporate-shield.png > SHA256SUMS
sha256sum -c SHA256SUMS
python3 - <<'PY'
from pathlib import Path
p=Path('README.md'); s=p.read_text(); s=s.replace('../../profile/assets/evident-corporate-seal.webp','corporate-seal.webp').replace('Run the included asset recovery script before publication to populate the original artwork and integrity manifest.','The original artwork is verified against the recorded source Git blobs.'); s=s.replace('**Craftsmanship.', '<p align="center"><img src="corporate-shield.webp" width="160" alt="Evident corporate shield" /></p>\n\n**Craftsmanship.') if 'src="corporate-shield.webp"' not in s else s; p.write_text(s)
PY
