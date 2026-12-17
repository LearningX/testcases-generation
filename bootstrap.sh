#!/usr/bin/env bash
# Bootstrap a new feature test-case workspace from this template.
# Usage: ./bootstrap.sh <feature-slug> <TASK_ID> "<Feature Name>" [dest-dir]
# Example: ./bootstrap.sh checkout CHK "Checkout" /home/deepak/checkout-tests
set -euo pipefail

SLUG="${1:?feature slug, e.g. checkout}"
TASK="${2:?task id, e.g. CHK}"
NAME="${3:?Feature Name, e.g. Checkout}"
SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="${4:-$SRC/../$SLUG-tests}"

if [ -e "$DEST" ] && [ -n "$(ls -A "$DEST" 2>/dev/null)" ]; then
  echo "ERROR: destination exists and is not empty: $DEST" >&2
  exit 1
fi

mkdir -p "$DEST/scripts"

# uppercase-safe sed; '|' used as path delimiter
subst() {
  sed -e "s/{{FEATURE_SLUG}}/${SLUG}/g" \
      -e "s/{{TASK_ID}}/${TASK}/g" \
      -e "s/{{FEATURE_NAME}}/${NAME}/g" \
      -e "s|{{WORKSPACE}}|${DEST}|g" \
      -e "s/{{PLATFORMS}}/iOS + Android/g" \
      "$1"
}

subst "$SRC/domain-spec.md"  > "$DEST/domain-spec.md"
subst "$SRC/story.md"        > "$DEST/story.md"
subst "$SRC/SKILL.md"        > "$DEST/SKILL.md"
subst "$SRC/AGENTS.md"       > "$DEST/AGENTS.md"
cp "$SRC/scripts/validate_csv.py" "$DEST/scripts/"
cp "$SRC/csv-header.csv" "$DEST/${SLUG}_TestCases_IEEE829.csv"

echo "Created feature workspace: $DEST"
echo "Next steps:"
echo "  1. Paste the raw user story into  $DEST/story.md"
echo "  2. Distil it into                 $DEST/domain-spec.md (AC list + REQ catalog)"
echo "  3. Sign-off, then generate        $DEST/${SLUG}_TestCases_IEEE829.csv"
echo "  4. Validate: python3 $DEST/scripts/validate_csv.py $DEST/${SLUG}_TestCases_IEEE829.csv"
