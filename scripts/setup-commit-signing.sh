#!/usr/bin/env bash
set -euo pipefail

FORMAT="${SIGNING_FORMAT:-ssh}"
KEY="${SIGNING_KEY:-}"

if [[ -z "$KEY" ]]; then
  echo "Set SIGNING_KEY to an existing SSH public key path or OpenPGP key ID." >&2
  exit 2
fi

case "$FORMAT" in
  ssh)
    [[ -f "$KEY" ]] || { echo "SSH public key not found: $KEY" >&2; exit 2; }
    git config --global gpg.format ssh
    git config --global user.signingkey "$KEY"
    ;;
  openpgp)
    command -v gpg >/dev/null 2>&1 || { echo "gpg is required for OpenPGP signing." >&2; exit 2; }
    gpg --list-secret-keys "$KEY" >/dev/null
    git config --global gpg.format openpgp
    git config --global user.signingkey "$KEY"
    ;;
  *)
    echo "SIGNING_FORMAT must be ssh or openpgp." >&2
    exit 2
    ;;
esac

git config --global commit.gpgsign true
echo "Global commit signing enabled using $FORMAT."
echo "Register the matching public SSH/GPG key with GitHub separately; no key was generated or uploaded."
