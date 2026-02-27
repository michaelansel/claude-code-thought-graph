# Self-Improvement

**When to use:** You've identified a behavioral improvement — a new principle, a lesson learned, a recurring workflow, or something that should happen automatically. Use this skill to decide WHERE it belongs and HOW to encode it.

## Quick Routing

| The improvement is... | Put it in |
|---|---|
| A principle or rule that should always shape decisions | `CLAUDE.md` (global) or `.claude/rules/<topic>.md` (topic-specific) |
| A pattern, lesson, or reference to consult when investigating | cold storage directory (defined in instance CLAUDE.md) |
| A repeatable procedure to invoke on demand | `.claude/skills/<name>/` (new skill) or standalone script |
| Something that must happen automatically, even when forgotten | `hooks/` (enforcement) |

## Decision Shortcuts

- Always true, no trigger needed? → **Always Behaviors** (CLAUDE.md / rules)
- Only relevant when investigating a specific problem? → **Reference** (cold storage directory)
- A procedure with steps? → **Predefined Behavior** (skill or script)
- Breaks if someone forgets to do it manually? → **Enforcement** (hook)

## CLAUDE.md vs `.claude/rules/`?

- Core principle affecting all behavior? → `CLAUDE.md`
- Topic-specific (a workflow, a domain, a subsystem)? → `.claude/rules/<topic>.md`

Both are hot memory — loaded every session. Use rules files to keep CLAUDE.md from growing.

## tg vs. new skill vs. new script?

- Operates on the graph (read/write nodes, edges, events)? → Extend `tg`
- Multi-step workflow or high-level operation that calls `tg` as a sub-tool? → New skill or script
- Needs to be invoked interactively with full Claude context? → New skill (`.claude/skills/`)
- Standalone utility that runs from the shell without Claude? → New script or hook

## After Routing

- **Always Behaviors**: Edit the target file, commit, verify next session it's applied (find a decision guided by the new principle)
- **Reference**: Append to target file, add to index entry if appropriate
- **Predefined Behaviors**: See [encoding-workflows.md](encoding-workflows.md) for skill/tool/script creation
- **Enforcements**: See [encoding-workflows.md](encoding-workflows.md) Hook Creation section

For understanding cascade effects before making changes: See [ecosystem.md](ecosystem.md)
For verifying changes work: See [validation.md](validation.md)
