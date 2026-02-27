# Plugin Rules Policy

## These files are plugin-managed

All files in `.claude/rules/thought-graph-plugin/` are managed by the **thought-graph plugin** and will be replaced on plugin updates.

**During self-improvement: NEVER modify or create files in `.claude/rules/thought-graph-plugin/`** — this directory is a symlink to the plugin's `instance-rules/` and any changes will be lost on the next plugin update.

## Where to put instance-specific rules

Create instance-owned files directly in `.claude/rules/` (alongside the `thought-graph-plugin/` directory):

```
.claude/rules/
├── thought-graph-plugin/     ← symlink (plugin-managed, do not touch)
│   ├── graph.md
│   ├── input-processing.md
│   └── plugin-rules-policy.md
├── your-rules.md             ← instance-owned (safe to edit)
└── another-rule.md           ← instance-owned (safe to edit)
```

## Self-improvement routing for instances

- **Generic graph behavior improvements** → propose upstream to thought-graph plugin
- **Instance-specific behavioral additions** → create in `.claude/rules/` (not inside `thought-graph-plugin/`)
- **Patterns and lessons** → cold storage directory (defined by instance CLAUDE.md)
