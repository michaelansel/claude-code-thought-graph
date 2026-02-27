---
name: learn
description: Retrospective learning that reviews guidance used and updates files via subagents
allowed-tools: Bash, Read, Write, Edit, Glob, Task
---

# Learn from Conversation

Retrospective learning from the current conversation. Reviews what guidance (skills, subagents, context docs) was used, brainstorms improvements based on how the conversation went, and autonomously either applies changes or creates graph proposals — no interactive checkpoints.

## When to Run

Run `/thought-graph:learn` at any of these trigger points:

- **End of session** — at end of major work threads.
- **After completing a major thread of work** in long sessions — capture learnings while they're fresh before moving on.
- **Pre-compaction** — if token budget allows before context is compressed.

## Goal

Extract learnings from the current conversation and either apply them directly (clarity improvements) or create graph proposals for async review (behavioral changes). This runs at the end of conversations once work is complete, as a retrospective quality improvement process.

## Prerequisites

- A conversation with meaningful work completed
- Work product should be finalized before running this command

## Process

### 1. Scan Conversation for Guidance Used

Review your conversation history (you have access to all prior messages) to identify guidance that was loaded or referenced.

**How to scan** - Look through the conversation for these patterns:

| Type | Detection Pattern | Path Format |
|------|-------------------|-------------|
| Skills/Commands | `<command-name>/[name]</command-name>` | `.claude/skills/[name]/SKILL.md` OR `.claude/commands/[name].md` |
| Custom subagents | `Task` tool with `subagent_type: "[name]"` (not "general-purpose" or "Explore") | `.claude/agents/[name].md` |
| Context docs | `Read` tool on `.claude/`, `Context/`, `CLAUDE.md`, `README.md` | Actual path from Read call |
| General-purpose subagent instructions | `Task` tool with embedded instructions in prompt | Note the instructions themselves |

**Important**: Skills/commands may exist in either `.claude/skills/` or `.claude/commands/`. Use Glob to verify actual file paths before proceeding (e.g., `Glob` for `**/*[name]*` in `.claude/`).

**Build inventory (internal, no checkpoint):**
```
Guidance Used:
- Skills: [list with paths]
- Custom subagents: [list with paths]
- Context docs: [list with paths]
- Embedded instructions: [note any significant inline subagent prompts]
- Resumable subagent IDs: [agentId: what it did — for potential follow-up in Step 3]
```

**Note**: General-purpose subagent prompts with substantial instructions (>20 lines) may indicate a candidate for extraction into a custom subagent or skill - flag these as proposals.

**Also scan for subagent self-learnings**: Look for `## Subagent Self-Learnings` sections in Task tool outputs. These contain insights from subagents that ran during the conversation. Collect and aggregate these learnings - they provide valuable input for improvement proposals since subagent conversations are otherwise invisible to the main context.

**Collect subagent IDs for potential follow-up**: Look for `agentId:` in Task tool outputs throughout the conversation. Record these IDs along with a brief note of what each subagent did. These IDs allow resuming subagents later to ask follow-up questions about their self-learnings or observations (see Step 3).

### 2. Brainstorm Improvements

For **each piece of guidance** (review everything — no filtering checkpoint), analyze:

- **What worked well?** - Instructions that were clear and effective
- **What was awkward or unclear?** - Steps that caused confusion or required interpretation
- **What was missing?** - Information that would have made execution smoother
- **What was incorrect?** - Bugs, outdated info, or wrong instructions encountered
- **What was unnecessary?** - Content that added noise without value

**Also scan for repeated approval patterns**: Identify commands approved multiple times (candidates for auto-approve) and complex repeated Bash patterns (candidates for scripts or subagents). Treat these as improvement proposals like any other.

Structure findings internally as improvement proposals:

```
## [Guidance File Name]
Path: [file path]

### Proposal 1: [Brief title]
- Problem: [What went wrong or was suboptimal]
- Evidence: [What happened in the conversation]
- Suggested fix: [Concrete change to make]
```

**Friction check before proposing**: For each potential improvement — especially for repeated actions or optimization patterns — ask yourself: "Is this actual friction that impacts the workflow, or just a pattern I noticed?" Only propose changes for genuine friction points that would meaningfully improve future conversations.

**Fix root causes, not symptoms**: When proposing improvements based on tool or script failures, prefer fixing the broken tool/script over documenting workarounds. Compensating documentation that works around broken behavior should be a last resort.

### 3. (Optional) Clarify Subagent Self-Learnings via Resume

If any subagent self-learnings from Step 1 mention something interesting but vague — e.g., "I noticed an inconsistency in section X" without elaboration — and the subagent's `agentId` was collected, resume that subagent to ask targeted follow-up questions. (See [Pattern 8 in using-subagents.md](../skill-authoring/using-subagents.md) for the full resumable subagents pattern.)

```
Task(
  resume: "[agentId from Step 1 inventory]",
  prompt: "In your self-learnings, you mentioned [observation]. Can you elaborate on what specifically you found and suggest a concrete fix?"
)
```

**Guidelines:**
- Only resume when the self-learning is genuinely unclear and would meaningfully inform a better improvement proposal
- Keep follow-up focused — ask one specific question, not open-ended "tell me more"
- Don't resume every subagent — this is for clarifying ambiguity, not routine review
- Feed clarified insights back into your improvement proposals before Step 4

**Why this works**: Subagents retain their full execution context (files read, patterns observed, reasoning performed). A resumed subagent can provide much richer detail than you could reconstruct from its summary output alone.

### 4. Detect Patterns

Scan the aggregated proposals for patterns across the conversation:
- Same type of friction appearing across multiple guidance files
- Repeated commands or Bash patterns that suggest automation candidates
- Missing cross-cutting guidance that should be in CLAUDE.md or rules

Add any cross-cutting proposals to the list.

### 5. Classify & Route Each Proposal

For every proposal, apply the classification rule:

**Does this change alter what the agent will DO, or only improve clarity of what it already does?**

#### AUTO-APPLY — preserves behavioral intent, improves clarity only:
- Typo, grammar, or formatting fixes in guidance files
- Adding clarifying examples to existing instructions
- Updating stale references (wrong paths, renamed tools, outdated commands)
- Removing demonstrably redundant content (duplicate instructions, dead sections)
- All changes to cold storage — historical records, not behavioral

#### PROPOSE VIA GRAPH NODE — alters behavioral intent:
- New rules or principles being added to hot/warm memory
- Removing or significantly rewording existing behavioral rules
- New skills, hooks, or enforcement mechanisms
- Changes to the self-improvement routing table
- Auto-approve additions (changes what runs without user oversight)
- New scripts or custom subagents

**When in doubt**: Classify as PROPOSE. It's better to surface a proposal and have the user accept it than to silently change behavior.

Build two lists:
```
AUTO-APPLY:
- [proposal]: [file] — [brief rationale for classification]

PROPOSE:
- [proposal]: [brief rationale for classification]
```

### 6. Execute

#### 6a. Auto-Apply via Subagents

For each AUTO-APPLY proposal, spawn an independent subagent. **Run subagents sequentially, not in parallel** — the approval system for edits doesn't handle concurrent requests well.

**Before spawning each subagent, identify the file type and use the matching template:**

##### For Skills/Commands (any file in `.claude/skills/` or `.claude/commands/`)

```
Task(
  subagent_type: "general-purpose",
  description: "Update [name]",
  prompt: "
**CRITICAL**: First invoke the skill-authoring skill by using the Skill tool with `skill: 'thought-graph:skill-authoring'`. Follow its guidance for making correct edits. Do NOT make skill edits without invoking skill-authoring first.

**File**: [path]
**Change**: [approved proposal - be specific]

**IMPORTANT**: This change has been classified as a clarity-only improvement (no behavioral change). Make the edit directly without asking for confirmation or presenting a checkpoint. You are autonomous — read the file, make the specified change, and report what was changed. Skip any checkpoints that would pause for user input.

Do NOT make changes beyond what is specified.

After completing, include a self-learning section:
---
## Subagent Self-Learnings
- **What worked well**: [observations]
- **What was challenging**: [difficulties]
- **Suggested improvements**: [to guidance being updated]
- **Patterns discovered**: [useful patterns]
---
"
)
```

##### For Custom Subagents (`.claude/agents/`)

```
Task(
  subagent_type: "general-purpose",
  description: "Update [name]",
  prompt: "
**File**: [path]
**Change**: [approved proposal - be specific]

**IMPORTANT**: This change has been classified as a clarity-only improvement (no behavioral change). Make the edit directly without asking for confirmation. You are autonomous — read the file, make the specified change, and report what was changed.

Ensure YAML frontmatter remains valid. Keep focused on core purpose. Do NOT make changes beyond what is specified.

After completing, include a self-learning section:
---
## Subagent Self-Learnings
- **What worked well**: [observations]
- **What was challenging**: [difficulties]
- **Suggested improvements**: [to guidance being updated]
- **Patterns discovered**: [useful patterns]
---
"
)
```

##### For Context Docs (other documentation files)

```
Task(
  subagent_type: "general-purpose",
  model: "haiku",
  description: "Update [name]",
  prompt: "
**File**: [path]
**Change**: [approved proposal - be specific]

**IMPORTANT**: This change has been classified as a clarity-only improvement (no behavioral change). Make the edit directly without asking for confirmation.

Read file, make change, maintain consistent formatting. Report what was changed. Do NOT make changes beyond what is specified.
"
)
```

##### Iterative Refinement via Resume (if needed)

Each edit subagent returns an `agentId`. If the edit wasn't quite right (too broad, wrong section, formatting issue), resume the subagent with specific feedback rather than spawning a new one:

```
Task(
  resume: "[agentId from the edit subagent]",
  prompt: "The change you made to [section] is [issue]. Please [specific correction]."
)
```

Only use this when the edit is close but needs adjustment — if the edit was fundamentally wrong, spawn a new subagent with corrected instructions instead.

#### 6b. Create Graph Nodes for Proposals

For each PROPOSE item, create a graph node using `tg`:

```bash
tg create "LEARN PROPOSAL: [brief title]" \
  --type task \
  --priority 2 \
  --body-file /tmp/learn-proposal-[name].md
```

Write the body file first with this structure:
```markdown
## Problem

[What went wrong or was suboptimal — specific, not vague]

## Evidence

[What happened in the conversation that demonstrates this — concrete examples]

## Suggested Change

[Exact change to make — specific enough to act on without re-investigation]

## Why This Alters Behavior

[Brief explanation of why this is PROPOSE not AUTO-APPLY]

## Risk Assessment

[What could go wrong if this change is applied incorrectly]
```

### 7. Summarize

After all subagents complete and graph nodes are created, report:

```
## Learning Summary

### Auto-Applied Changes
- [file]: [brief description of change]
- [file]: [brief description of change]

### Proposals Created (Review when convenient)
- [node id]: [LEARN PROPOSAL title]
- [node id]: [LEARN PROPOSAL title]

### Skipped (No Actionable Finding)
- [guidance name]: [why — e.g., worked well, no issues found]

## /learn Process Self-Assessment

### What worked well
- [e.g., guidance detection was accurate, proposals were well-scoped]

### What was challenging
- [e.g., hard to classify a specific proposal, subagent made unexpected changes]

### Improvements to /learn itself
- [e.g., add detection for X pattern, clarify classification rule for Y]
```

**Why self-assessment matters**: The `/thought-graph:learn` skill should practice what it preaches. If improvements to `/learn` itself are identified, classify and route them like any other proposal.

## Troubleshooting

**No guidance detected**: The conversation may not have used any skills or read guidance files. This is fine — not every conversation generates learnings for guidance files.

**Subagent fails to update**: Check that the file path is correct and the file exists. The subagent will report specific errors.

**Skill-authoring not invoked properly**: Ensure the subagent prompt explicitly tells it to invoke the skill-authoring skill for skill updates.

**Subagent asks for confirmation**: Edit subagents should be autonomous and not checkpoint. If this happens, ensure the prompt includes the classification rationale and "Make the edit directly without asking for confirmation."

**Changes too broad**: If a subagent makes changes beyond what was specified, the change should be reverted and re-attempted with more specific instructions.

**Proposal node not created**: Verify `tg` command succeeded and `--body-file` path exists before the command runs.
