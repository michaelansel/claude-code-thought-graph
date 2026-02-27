# thought-graph

A Claude Code plugin for graph-based thought tracking — capture, refine, and execute ideas.

## What it does

- **`tg`** — CLI for a JSONL-based thought graph (create, show, close, link, list, update, ready, log)
- **SessionStart hook** — injects the ready queue into every session context
- **Stop hook** — auto-commits graph changes; optionally blocks if high-priority work exists
- **Skills** — `skill-authoring`, `learn`, `self-improvement`
- **Instance rules** — generic graph and input processing rules, symlinked into instances

## Installation

```bash
claude plugin install thought-graph@michaelansel
```

## Instance Setup

After installing the plugin, run setup in your instance directory:

```bash
CLAUDE_PLUGIN_ROOT=~/.claude/plugins/cache/michaelansel/thought-graph/*/
bash $CLAUDE_PLUGIN_ROOT/scripts/setup.sh
```

This creates two symlinks:
- `./tg → $PLUGIN_ROOT/tg` — CLI access
- `.claude/rules/thought-graph-plugin → $PLUGIN_ROOT/instance-rules/` — rules access

## Quick Start

```bash
./tg create "My first thought" --type thought --no-body
./tg ready
./tg show <id>
./tg close <id> --reason "done"
```

## Instance Template

Use `instance-template/` as a starting point for new instances:
- `CLAUDE.md` — behavioral instructions
- `.gitignore` — ignores symlinks
- `graph/.gitkeep` — initializes graph directory

## Composition

thought-graph composes cleanly with other plugins. It has zero dependency on C-3PO or any external service.
