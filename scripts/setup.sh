#!/bin/bash
# thought-graph instance setup script
# Usage: setup.sh [PLUGIN_ROOT]
# Creates symlinks in the current instance directory.
# Idempotent — safe to re-run.

PLUGIN_ROOT="${1:-${CLAUDE_PLUGIN_ROOT:-$(dirname "$(dirname "$(realpath "$0")")")}}"
INSTANCE_ROOT="$(pwd)"

echo "thought-graph setup: PLUGIN_ROOT=$PLUGIN_ROOT"

# Create .claude/rules/ if missing
mkdir -p "$INSTANCE_ROOT/.claude/rules"

# Symlink tg CLI into instance root (so ./tg works)
tg_target="$PLUGIN_ROOT/tg"
tg_link="$INSTANCE_ROOT/tg"
if [ -L "$tg_link" ]; then
    current=$(readlink "$tg_link")
    if [ "$current" != "$tg_target" ]; then
        rm "$tg_link"
        ln -s "$tg_target" "$tg_link"
        echo "Updated symlink: tg → $tg_target"
    else
        echo "tg symlink already current."
    fi
elif [ ! -e "$tg_link" ]; then
    ln -s "$tg_target" "$tg_link"
    echo "Created symlink: tg → $tg_target"
else
    echo "WARNING: $tg_link exists as a real file, not replacing."
fi

# Single directory symlink: .claude/rules/thought-graph-plugin → plugin's instance-rules/
rules_target="$PLUGIN_ROOT/instance-rules"
rules_link="$INSTANCE_ROOT/.claude/rules/thought-graph-plugin"
if [ -L "$rules_link" ]; then
    current=$(readlink "$rules_link")
    if [ "$current" != "$rules_target" ]; then
        # Must rm+ln (not ln -sf) — ln -sf on a symlink-to-dir creates inside the dir
        rm "$rules_link"
        ln -s "$rules_target" "$rules_link"
        echo "Updated symlink: thought-graph-plugin → $rules_target"
    else
        echo "thought-graph-plugin symlink already current."
    fi
elif [ -e "$rules_link" ]; then
    echo "WARNING: $rules_link exists as a real file/dir, not replacing. Remove manually to use plugin version."
else
    ln -s "$rules_target" "$rules_link"
    echo "Created symlink: thought-graph-plugin → $rules_target"
fi

# Ensure graph dir exists
mkdir -p "$INSTANCE_ROOT/graph"

echo "thought-graph instance setup complete."
