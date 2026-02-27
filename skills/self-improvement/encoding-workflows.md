# Encoding Workflows: Skills, Tools, Scripts, and Hooks

How to create, update, and maintain predefined behaviors.

## What Belongs Where

```
"Does this need Claude context to execute?"
├─ YES → Create a SKILL (.claude/skills/name/SKILL.md)
│
├─ NO → "Does it operate on the graph?"
│       ├─ YES → Extend tg or create a new Python tool
│       │
│       └─ NO → "Is it a lightweight single-purpose utility?"
│               ├─ YES → Create a CLI script (Python with argparse)
│               │
│               └─ NO → Should this be a HOOK instead?
│                       (Executes automatically, not on-demand)
```

## Skill Creation

Skills live in `.claude/skills/<name>/` with a `SKILL.md` and optional supporting files.

**Content template:**
```markdown
# [Skill Name]

**When to use:** [Single sentence]
**Input:** [What the user provides]
**Output:** [What the skill delivers]

## Overview
[2-3 paragraphs]

## Execution Steps
1. Step 1...
2. Step 2...

## Quality Checklist
- [ ] Output meets acceptance criteria
- [ ] Edge cases handled
- [ ] Result committed/recorded appropriately
```

**Workflow:**
1. Define the need — what repetitive workflow is this automating?
2. Name clearly — skill names should be verbs (generate-*, update-*, process-*)
3. Write spec using the template; be detailed but concise
4. Test in isolation — can someone follow steps and get expected output?
5. Commit: `skill: add [skill-name]`

## Python Tool Creation

When to create a Python tool: operating on the graph, complex logic, called repeatedly.

**Workflow:**
1. Define scope — what specific task does this solve?
2. Use standard library first; minimize external dependencies
3. Make executable — shebang + chmod +x
4. Add help text — argparse with clear descriptions
5. Test with real graph data (development data ≠ production)
6. Commit: `tool: add [tool-name] for [purpose]`

## CLI Script Creation

For lightweight single-purpose utilities.

**Workflow:**
1. Single purpose — does one thing well
2. Clear input/output — user knows exactly what to expect
3. Minimal dependencies — Python stdlib preferred
4. Clear error messages that explain what went wrong
5. Commit: `script: add [name] for [purpose]`

## Hook Creation

Hooks live in `hooks/` and fire automatically on system events.

**When to create a hook:**
- Something that MUST happen automatically
- Triggered by session events (start, stop, message arrival)
- Can't be forgotten because it runs unconditionally

**Workflow:**
1. Identify the trigger — when should this execute?
2. Write minimal logic — hooks should be fast
3. Ensure idempotence — safe to run multiple times
4. Test thoroughly — breaking hooks breaks sessions
5. Document trigger clearly in code comments — when/why does this run?
6. Commit: `hook: add [name] triggered by [event]`

## Validation Checklist

For any predefined behavior before committing:
- [ ] Solves a real, repetitive problem
- [ ] Well-named (clear from name what it does)
- [ ] Documented (code comments + help text)
- [ ] Tested manually with real data (not just sample data)
- [ ] Committed to git with clear commit message
- [ ] Edge cases handled (graceful failure, clear error messages)

## Discovery

How to find existing predefined behaviors:
- **Skills**: `ls .claude/skills/`
- **Tools**: `ls *.py` in project root
- **Hooks**: `ls hooks/`
