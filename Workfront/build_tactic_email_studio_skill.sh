#!/usr/bin/env bash
# Builds the tactic-email-studio skill zip for upload to Claude.
#
# The zip holds one folder, tactic-email-studio/, with exactly one SKILL.md
# (create/ and edit/ hold create-mode.md and edit-mode.md, not skills).
# macOS metadata (__MACOSX/, ._ files, .DS_Store) and Python caches are left
# out; Finder's "Compress" adds them.
# Usage: Workfront/build_tactic_email_studio_skill.sh  (writes Workfront/dist/tactic-email-studio.zip)
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
OUT_DIR="$HERE/dist"
OUT="$OUT_DIR/tactic-email-studio.zip"
mkdir -p "$OUT_DIR"
rm -f "$OUT"

(cd "$HERE" && zip -qrX "$OUT" tactic-email-studio \
  -x '*/.DS_Store' '*/._*' '*/__pycache__/*' '*.pyc')

count="$(unzip -l "$OUT" | grep -c '/SKILL.md$' || true)"
if [ "$count" != "1" ]; then
  echo "Expected exactly one SKILL.md in the zip, found $count" >&2
  exit 1
fi
echo "Built $OUT"
