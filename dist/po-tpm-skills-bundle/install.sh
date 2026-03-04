#!/usr/bin/env bash
set -euo pipefail

# Resolve the plugin root — default to ~/.claude/plugins/product-agents
PLUGIN_ROOT="${1:-$HOME/.claude/plugins/product-agents}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TIMESTAMP="$(date +%Y%m%d-%H%M%S)"

echo "Installing product-agents plugin to: $PLUGIN_ROOT"
mkdir -p "$PLUGIN_ROOT"

# ── 1. Plugin manifest (.claude-plugin/) ──────────────────────────────────────
MANIFEST_SRC="$SCRIPT_DIR/.claude-plugin"
MANIFEST_DST="$PLUGIN_ROOT/.claude-plugin"
if [ -e "$MANIFEST_DST" ]; then
  mv "$MANIFEST_DST" "${MANIFEST_DST}.bak.$TIMESTAMP"
  echo "Backed up existing .claude-plugin/ to ${MANIFEST_DST}.bak.$TIMESTAMP"
fi
cp -R "$MANIFEST_SRC" "$MANIFEST_DST"
echo "Installed .claude-plugin/"

# ── 2. Agent definitions (agents/) ───────────────────────────────────────────
AGENTS_SRC="$SCRIPT_DIR/agents"
AGENTS_DST="$PLUGIN_ROOT/agents"
if [ -e "$AGENTS_DST" ]; then
  mv "$AGENTS_DST" "${AGENTS_DST}.bak.$TIMESTAMP"
  echo "Backed up existing agents/ to ${AGENTS_DST}.bak.$TIMESTAMP"
fi
cp -R "$AGENTS_SRC" "$AGENTS_DST"
echo "Installed agents/ ($(ls "$AGENTS_SRC" | wc -l | tr -d ' ') agent definitions)"

# ── 3. Skill implementations (skills/) ───────────────────────────────────────
SKILLS_SRC="$SCRIPT_DIR/skills"
SKILLS_DST="$PLUGIN_ROOT/skills"
mkdir -p "$SKILLS_DST"

for skill_path in "$SKILLS_SRC"/*; do
  skill_name="$(basename "$skill_path")"
  destination="$SKILLS_DST/$skill_name"

  if [ -e "$destination" ]; then
    backup="${destination}.bak.$TIMESTAMP"
    mv "$destination" "$backup"
    echo "Backed up existing $skill_name to $backup"
  fi

  cp -R "$skill_path" "$destination"
  echo "Installed skill: $skill_name"
done

echo ""
echo "✓ Installation complete."
echo "  Plugin root : $PLUGIN_ROOT"
echo "  Agents      : $AGENTS_DST"
echo "  Skills      : $SKILLS_DST"
