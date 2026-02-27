# Create Path - Building a New Skill

This document contains the steps specific to **creating a new skill from scratch**. You're reading this because:
1. The user chose **Skill** (not Command) in Step 2
2. The skill doesn't exist yet

**Note**: For slash commands, the creation process is handled directly in Step 2a of SKILL.md.

## 3a. Understand the Need

**CHECKPOINT**: Ask the user about the skill they want to create:
- What task or workflow should this skill automate?
- When should Claude automatically invoke this skill?
- What are the trigger phrases users might use?
- Is this skill specific to this project or general-purpose?
- What steps are typically involved in this process?

**Listen for**:
- Scope (is this trying to do too much? Should it be multiple skills?)
- Clarity (can you articulate exactly when this should trigger?)
- Specificity (concrete use cases vs. vague intentions)

After gathering information, **proceed to the next step in this file**.

## 4. Review Existing Skills

Search for similar or related skills to:
- Learn from existing patterns in this repository
- Avoid duplication
- Ensure naming consistency
- Understand the established style

Use Grep to search for keywords in existing skills:
```bash
rg -i "keyword" .claude/skills/*/SKILL.md
```

Review 1-2 similar skills to understand structure and style.

## 5. Design the Skill Metadata

Work with the user to craft:

**Skill Name**:
- Lowercase letters, numbers, hyphens only
- Maximum 64 characters
- Descriptive but concise (e.g., `create-hiring-project`, `process-meeting-transcripts`)
- Use verb-noun pattern when possible (e.g., `write-interview-summary`, not `interview-summary-writer`)

**Skill Description**:
- Maximum 1024 characters
- **Must include both WHAT and WHEN**
- WHAT: Brief explanation of functionality
- WHEN: Specific trigger phrases and use cases

**Description Pattern**:
```
[What it does]. Use this skill when the user asks to "[trigger phrase 1]", "[trigger phrase 2]", or [general scenario]. ([optional: scope note])
```

**Example**:
```
Processes Audio Hijack meeting transcripts with metadata enrichment and AI-powered summarization. Invoke when user asks to "process transcripts", "process my meetings", or "summarize my meetings". (project)
```

**CHECKPOINT**: Present the proposed name and description. Get user approval before proceeding.

## 7. Create the Skill Structure

Create the skill directory and files:

**Directory**: `.claude/skills/[skill-name]/`

**Required file**: `SKILL.md` with structure:
```markdown
---
name: skill-name
description: [crafted description]
---

# [Skill Title]

## Goal

[1-2 sentences about the skill's purpose and desired outcome]

## Prerequisites

[Optional: Required tools, files, or setup]

## Process

[Numbered steps with CHECKPOINT markers]

## [Additional Sections as Needed]

- Expected Output
- Troubleshooting
- Integration with Other Tools
- Common Pitfalls to Avoid
- Supporting Tools
```

**Optional supporting files**:
- `README.md` - User-facing documentation
- `reference.md` - Detailed technical reference
- `examples.md` - Example use cases
- `scripts/` - Executable scripts
- `templates/` - File templates
- Subagent instruction files (see `write-interview-summary` for examples)

**CHECKPOINT**: Review the created structure with the user.

**After completing these steps, return to the main skill and proceed to Step 5 (Design or Update the Process Flow).**
