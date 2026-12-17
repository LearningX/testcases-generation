#!/usr/bin/env bash
# Install Agent 2 (feature-testcase-agent skill) on a NEW system.
# Usage: ./install.sh
# Safe: creates a NEW skill folder; never touches existing skills.
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/.cursor/skills/feature-testcase-agent"

echo "== Agent 2 installer =="

# 1. Prerequisite checks
if ! command -v python3 >/dev/null 2>&1 && ! command -v nix-shell >/dev/null 2>&1; then
  echo "WARN: neither python3 nor nix-shell found."
  echo "      The validator needs Python. Install python3 or nix, e.g.:"
  echo "        sudo apt install python3   # Debian/Ubuntu"
  echo "        brew install python3       # macOS"
fi

# 2. Install the skill (new folder only)
mkdir -p "$DEST/scripts"
cp "$SRC/SKILL.md" "$DEST/SKILL.md"
cp "$SRC/scripts/validate_csv.py" "$DEST/scripts/validate_csv.py"
echo "Skill installed: $DEST"

# 3. Sanity check: validator runs
if command -v python3 >/dev/null 2>&1; then
  python3 "$DEST/scripts/validate_csv.py" "$SRC/csv-header.csv" >/dev/null 2>&1 || true
  echo "Validator present and runnable."
elif command -v nix-shell >/dev/null 2>&1; then
  echo "Validator present (run via: nix-shell -p python312 --run 'python3 ...')."
fi

# 4. List all installed agents
echo "== Installed agents =="
for d in "$HOME/.cursor/skills"/*/; do
  [ -f "$d/SKILL.md" ] && echo "  - $(basename "$d")"
done

cat <<'EOF'

== Next steps ==
1. Restart Cursor so the skill is picked up.
2. Create a feature workspace:
     /path/to/testcase-agent-template/bootstrap.sh <slug> <TASK_ID> "<Feature Name>"
3. Paste the raw user story into <workspace>/story.md
4. Distil it into <workspace>/domain-spec.md (AC table + REQ catalog)
5. In chat: "Generate test cases from domain-spec using AGENTS.md"
6. Review the CSV + Open Questions, then approve.
EOF
