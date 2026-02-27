# thought-graph Plugin

A graph-based thought tracker for Claude Code — capture, refine, and execute ideas.

## What this repo is

This is the `thought-graph` plugin. It provides:
- `tg` — the graph CLI tool (create, show, close, link, list, update, ready, log)
- `hooks/` — SessionStart (ready queue injection) and Stop (auto-commit, safety checks) hooks
- `skills/` — skill-authoring, learn, self-improvement
- `instance-rules/` — plugin-managed rules symlinked into instances
- `instance-template/` — starter files for new instances

## Composition discipline

thought-graph is commonly composed with other plugins and instance-specific customizations. When working on this repo, ensure changes are **generic** and don't entangle with specific instances, coordination systems, or other plugins.

If a feature references a specific user, external service, or non-graph concept, it belongs in the instance, not here.

Examples of what does NOT belong here:
- References to specific people or projects
- C-3PO, coordination systems, message buses
- Report workflows specific to one instance
- Collaboration models (CP1/CP2, double diamond) — instance-specific

## Architecture

`tg` is a self-contained CLI that stores graph data in `graph/events.jsonl` relative to cwd.

The SessionStart hook injects the ready queue at session start.
The Stop hook auto-commits graph changes and optionally blocks to enforce work completion.

Plugin rules live in `instance-rules/` and are symlinked into instances as `.claude/rules/thought-graph-plugin/`.
