---
name: skill-authoring
description: Guides creation, updating, or validation of Claude agent skills and slash commands following best practices. Invoked when the user asks to "create a new skill", "create a command", "update a skill", "make a skill for [task]", "make a command for [task]", or is working on any skill/command development. (project)
allowed-tools: [Read, Write, Edit, Glob, Grep, WebFetch]
---

# Create, Update, or Validate Skills and Commands

This skill guides the interactive process of creating or updating Claude agent **skills** and **slash commands** to follow best practices for discoverability, maintainability, and effectiveness.

## Goal

Work collaboratively with the user to create or update a high-quality skill or command that:
- Has a specific, focused purpose (one capability per skill/command)
- Uses the right mechanism (skill vs command) for the use case
- Is easily discoverable through clear name and description
- Follows established documentation patterns and current best practices
- Provides clear guidance for execution
- Uses progressive disclosure for complex contexts (skills only)

## Prerequisites

- Understanding of the task/workflow to be automated
- Access to existing skills for reference patterns
- Knowledge of best practices from official documentation

## Process

### 1. Load Complete Official Documentation

**CRITICAL: ALWAYS start by loading ALL official documentation** - the entire content is relevant to creating/updating skills.

Use WebFetch to load these full pages (not summaries):
- **Skills Overview**: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
  - Prompt: "Return the complete documentation page verbatim. Include all content."
- **Skills Best Practices**: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
  - Prompt: "Return the complete best practices page verbatim. Include all guidance."
- **Claude Code Skills**: https://code.claude.com/docs/en/skills.md
  - Prompt: "Return the complete documentation page verbatim. Include all content."
- **Claude Code Slash Commands**: https://code.claude.com/docs/en/slash-commands.md
  - Prompt: "Return the complete documentation page verbatim. Include all content."

**Use these as the definitive source of truth for all structural and content decisions throughout this process.**

### 2. Determine: Skill or Command?

**CRITICAL DECISION**: Before proceeding, determine whether to create a **Skill** or a **Slash Command**.

| Factor | Slash Command | Skill |
|--------|---------------|-------|
| **Invocation** | User types `/command` explicitly | Claude auto-discovers based on context |
| **Best for** | Quick prompts invoked manually | Complex workflows triggered automatically |
| **Structure** | Single `.md` file | Directory with `SKILL.md` + supporting files |
| **Discovery** | User must know the command exists | Claude detects when relevant |

**Choose a Slash Command when:**
- User invokes the same prompt repeatedly and wants a shortcut
- It fits in a single markdown file (no scripts, templates, or reference docs)
- User wants explicit control over when it runs
- It's an operational workflow triggered at specific times (e.g., start-of-day, end-of-day)

**Choose a Skill when:**
- Claude should discover it automatically from natural language requests
- Multiple files are needed (scripts, templates, reference documentation)
- It's a complex multi-step workflow with progressive disclosure
- It encodes domain knowledge Claude should apply proactively

**Quick decision test**: Ask the user: *"Do you want to type a command to invoke this, or should Claude figure out when to use it?"*

**CHECKPOINT**: Confirm with the user whether this should be a **Skill** or **Command**.

- **If Command**: Proceed to [Step 2a: Create Command](#2a-create-command)
- **If Skill**: Proceed to [Step 3: Determine Skill Path](#3-determine-skill-path)

### 2a. Create Command

For slash commands, the process is simpler:

1. **Choose a name**: Lowercase, hyphens allowed (e.g., `start-of-day`, `review-code`)
2. **Create the file**: `.claude/commands/[command-name].md`
3. **Write the prompt**: Single markdown file with frontmatter and instructions

**Command file structure**:
```markdown
---
description: Brief description shown in /help output
---

# Command Title

[Detailed description of what this command does]

## [Optional sections as needed]

[Detailed instructions, steps, expected outputs, etc.]
```

**Frontmatter options** (all optional per docs, but `description` is required by convention):

| Field | Purpose | Default |
|-------|---------|---------|
| `description` | **Required** — shown in `/help` | First line of content |
| `allowed-tools` | Restrict which tools the command can use | Inherits from conversation |
| `argument-hint` | Show expected arguments in autocomplete | None |
| `model` | Use a specific model | Inherits from conversation |
| `disable-model-invocation` | Prevent Skill tool from calling this | false |

**CHECKPOINT**: Create the command file and confirm it works by having the user test `/command-name`.

Once confirmed, skip to **Step 11: Document and Finalize**.

### 3. Determine Skill Path and Load Appropriate Guidance

Determine the appropriate path based on user's request:

**If user mentions a specific skill name**:
- Check if `.claude/skills/[skill-name]/SKILL.md` exists
- If it exists:
  - **Validation-only request** (e.g., "check the search-notes skill", "review X skill"): Skip to Step 9 (Validate Against Best Practices) - no path file needed
  - **Update request** (e.g., "update", "improve", "fix"): Load [update-path.md](update-path.md)
- If it doesn't exist: **Create Path** - Load [create-path.md](create-path.md)

**If user describes functionality without naming a skill**:
- Search for similar skills using Grep to check if something similar already exists
- If found, ask user if they want to update the existing skill or create a new one
- Load appropriate path based on their answer

### 4. Execute Path-Specific Steps

**For validation-only requests**: Skip this step and proceed directly to Step 9 (Validate Against Best Practices).

**For create/update requests**: Follow the steps in the loaded file ([create-path.md](create-path.md) or [update-path.md](update-path.md)).

**After completing the path-specific steps, return here and proceed to Step 5.**

### 5. Design or Update the Process Flow

**Note**: Skip steps 5-8 if this is a validation-only request.

Outline the skill's execution steps:
- Number each major step
- Identify decision points and branches
- Mark where user input is needed (CHECKPOINT)
- Note any prerequisite conditions
- List expected outputs

**Good process characteristics**:
- Clear sequential flow
- Explicit checkpoints for user interaction
- Handles common failure cases
- Provides status updates
- Defines success criteria

**CHECKPOINT**: Show the process outline to the user. Refine based on feedback.

### 6. Write or Update the SKILL.md Content

**CHECKPOINT**: Before making any edits, present the specific changes you plan to make:
- For new skills: Show the proposed structure and key content sections
- For updates: Show what will change (summarize old → new for each edit)

Get explicit approval before editing files. Do not proceed until user confirms.

**For new skills**: Write the full skill content following the approved outline from step 4 and the structure/content guidelines from the official best practices loaded in Step 1.

**For existing skills**: Make the specific updates requested by the user, ensuring changes align with best practices from Step 1.

**Apply all guidance from the official documentation**, including:
- Required sections and their content (Goal, Prerequisites, Process)
- YAML frontmatter requirements
- Formatting and style guidelines
- Progressive disclosure patterns
- Size optimization techniques
- Naming conventions and terminology

### 7. Add Optional Sections as Needed

Based on the skill's complexity and the official best practices guidance, consider adding relevant optional sections such as:
- Expected Output
- Troubleshooting
- Integration with Other Tools/Skills
- Common Pitfalls to Avoid
- Supporting Tools

**Required: Add `/learn` suggestion** - Every skill should end with a suggestion to run `/learn` once the work is complete. Add this after the final step or checkpoint:

```markdown
Once complete, consider running `/learn` to capture any improvements to this skill based on how it performed.
```

Refer to the official documentation and existing reference skills for appropriate content and structure.

### 8. Optimize for Size

**Why size matters**: When a skill triggers, the entire SKILL.md loads into the context window. Context is shared with system prompt, conversation history, and the user's request. Every character competes for space.

**Qualitative guidance** (from Anthropic best practices):
- "Does Claude really need this explanation?"
- "Can I assume Claude knows this?"
- "Does this paragraph justify its context cost?"

Claude is already very smart. Only add context Claude doesn't already have.

**Measure size** using `wc -c` (characters correlate with tokens at ~4 chars/token):
```bash
wc -c .claude/skills/[skill-name]/SKILL.md
```

**Size thresholds** (for SKILL.md files):

| Size | Characters | Tokens (approx) | Recommendation |
|------|-----------|-----------------|----------------|
| Small | <15,000 | <3,750 | Optimal - no action needed |
| Medium | 15,000-25,000 | 3,750-6,250 | Good - review if approaching upper limit |
| Large | 25,000-40,000 | 6,250-10,000 | Consider progressive disclosure |
| Very Large | >40,000 | >10,000 | Should split into supporting files |

**Note**: Anthropic's "500 lines" guidance corresponds to ~25,000 characters for typical markdown. Skills in the 15,000-25,000 range are working well and don't need restructuring unless there are clear separable sections.

**Progressive disclosure**: Split content into supporting files when:
- Sections are mutually exclusive (e.g., create path vs update path)
- Reference material isn't needed for every invocation
- The split provides meaningful benefit, not just size reduction

**For custom subagents (.claude/agents/):**
- **Prioritize effectiveness over efficiency**
- Comprehensive system prompts lead to better autonomous execution
- Subagents have isolated context—verbosity doesn't impact parent conversation
- Focus on thoroughness: better to be verbose than ambiguous

### 9. Validate Against Best Practices

**IMPORTANT: Always start by reading the current file state**. Before validating, use the Read tool to load the actual SKILL.md file contents (and any supporting files). Never validate against your mental model or assumptions—always validate against what is actually written in the files.

**For validation-only requests**: This read step is particularly critical since you may not have seen the file contents yet in this conversation.

**Check for custom subagent usage:**
1. Look for `Task` tool in allowed-tools
2. Search skill content for `subagent_type:` patterns with custom subagent names (not "general-purpose" or "Explore")
3. If custom subagent found:
   - **CHECKPOINT**: "This skill uses the [name] custom subagent. Should I validate both the skill and the subagent configuration, or just the skill file?"
   - **If both**: Load [custom-subagents.md](custom-subagents.md) and validate the subagent file at `.claude/agents/[name].md` against custom subagent best practices
   - **If skill only**: Proceed with skill validation only

**Measure file size** before validating:
```bash
wc -c .claude/skills/[skill-name]/SKILL.md  # For skills
wc -c .claude/commands/[command-name].md     # For commands
```

**Compare the skill systematically against ALL criteria from the official best practices loaded in Step 1**, including:

- **YAML Frontmatter**: name, description, allowed-tools requirements
- **Structure and Content**: Required sections, formatting, CHECKPOINT markers
- **Discoverability**: Naming, trigger phrases, specificity
- **Focus**: Single capability, appropriate scope
- **Size**: Report character count; under 25,000 is good, over 40,000 needs splitting (see Step 8)
- **Code Quality**: Error handling, documentation, path conventions
- **Testing**: Evaluation scenarios, multi-model compatibility
- **Learning Integration**: Ends with `/learn` suggestion for retrospective improvement

**For commands, validate against these criteria:**

- **Frontmatter**: Has `description` field (required by convention)
- **Single-file structure**: Content is self-contained (no references to supporting files that don't exist)
- **Appropriate scope**: Task fits single-file format (no complex progressive disclosure needed)
- **Clear invocation**: Name is intuitive for tab completion

Create a validation checklist from the official documentation and review each item.

**CHECKPOINT**: Present validation findings to the user.

**For validation-only requests**:
- If deviations found, ask if they want to update the skill to fix them
- If yes, switch to Update Path by loading [update-path.md](update-path.md) and proceeding from step 3
- If no, end here

**For create/update requests**:
- If any items are not met, make corrections before proceeding to testing

### 10. Test the Skill

**Note**: Skip this step if validation-only request.

**CHECKPOINT**: Follow the testing guidance from the official best practices documentation:

1. Create minimum three evaluation scenarios
2. Test trigger phrases from the description
3. Test with fresh Claude instances to observe real usage
4. Test across different models (Haiku, Sonnet, Opus) if critical
5. Verify outputs and error handling

Document any issues found and refine the skill.

### 11. Document and Finalize

**Note**: Skip this step if validation-only request.

**Update project documentation** (if needed):
- Add skill to README.md list
- Update CLAUDE.md if skill requires special invocation patterns
- Document any new conventions established

**CHECKPOINT**: Show the final skill to the user. Confirm it meets their needs.

Once the user confirms the skill work is complete, suggest: "Would you like to run `/learn` to capture any improvements to the skill-authoring process itself?"

## Additional Learnings (Beyond Official Docs)

**These are project-specific insights not covered in the official best practices:**

**Integration Patterns**:
- Skills can invoke other skills: `invoke the [skill-name] skill`
- Don't duplicate content between skills - reference instead
- Consider workflow sequences: which skills naturally follow this one?

**Progressive Disclosure Threshold**:
- Skills under 25,000 characters are working well and don't need restructuring
- Split when sections are mutually exclusive (e.g., create path vs update path)
- Sequential steps should stay together even if large
- Reference material that isn't needed every invocation is a good split candidate

**Section Structure**:
- "When to Use This Skill" sections inside SKILL.md are redundant (trigger phrases belong in YAML description)
- Remove this section when found in existing skills
- Official docs don't recommend this pattern; it's a local convention that should be cleaned up

## Common Patterns in This Repository

**Reference these existing skills and commands for structure examples:**

### Skills (Auto-Discovered)

**Content Generation**: `write-interview-summary`, `create-job-description`
- Context gathering phase
- Interactive refinement with checkpoints
- Quality validation
- File updates

**Information Processing**: `search-notes`, `analyze-transcripts`
- Locate and validate inputs
- Transform/enrich data
- Generate outputs
- Report results

**Project Setup**: `create-hiring-project`, `create-project`
- Directory structure creation
- Template file generation
- Configuration with user inputs

**Workflow Automation**: `process-meeting-transcripts`
- Sequential steps executing tools
- Status reporting throughout
- Batch operations on multiple items

### Commands (Explicitly Invoked)

**Operational Workflows**: `start-of-day`, `end-of-day-closeout`
- Run at specific times (morning, evening)
- User triggers explicitly with `/command-name`
- Single-file implementation in `.claude/commands/`

**Retrospective**: `learn`
- Run at end of work sessions
- Reviews guidance used and proposes improvements
- Updates guidance files via subagents

**Context Management**: `pre-compaction`
- Run when context is running low
- Captures learnings, decisions, and context for continuity
- Creates LEARNINGS.md in project folder

## Using Subagents in Skills

Subagents are specialized AI assistants that skills can delegate to for focused work. Each operates with its own context window, preserving main conversation context while handling complex subtasks.

### Decision 1: Should This Skill Use a Subagent?

**Use a subagent when:**
- Complex, multi-step operations that consume significant context
- Variable-scope work where processing amount is unpredictable
- Exploratory tasks (searching, validating, discovering structure)
- Context preservation is critical (keep main conversation clean)

**Don't use a subagent when:**
- Simple, single-step operations (use tools directly)
- Tasks requiring direct user interaction (subagents run autonomously, though parent-mediated iteration is possible via resume — see Pattern 8)
- Context handoff overhead outweighs benefits

**Quick checks:**
- ❓ Single file operation? → Use Read/Edit tool, not subagent
- ❓ Need user iteration? → Handle in main conversation, or use subagent + resume for parent-mediated iteration
- ❓ Unpredictable scope? → ✅ Good candidate for subagent
- ❓ Complex preparation work? → ✅ Good candidate for subagent

### Decision 2: General-Purpose or Custom Subagent?

**Use general-purpose subagent when:**
- ✅ Instructions are specific to ONE skill's workflow (even if 100+ lines)
- ✅ Scope/approach varies by context (different projects, structures, situations)
- ✅ Standard tools sufficient
- ✅ No need for automatic delegation across multiple skills

**Example**: write-interview-summary preparation (102 lines, skill-specific, variable scope)

**Use custom subagent when:**
- ✅ Multiple skills will invoke the same capability
- ✅ Consistent behavior required across all contexts
- ✅ Automatic delegation valuable (description triggers it)
- ✅ Special tool restrictions needed

**Example**: search-notes (used by multiple skills, consistent search approach, restricted tools)

**Key insight**: Instruction length is NOT the deciding factor. Create custom subagents for broadly reusable capabilities, not just because instructions are long.

### Resumable Subagents

All subagents are resumable. Every Task invocation returns an `agentId` that can be passed via `resume` to continue the conversation with full prior context retained. This enables iterative workflows: review output, get user feedback, resume with follow-up. See [Pattern 8 in using-subagents.md](using-subagents.md) for details and examples.

### Critical: Capturing Subagent Learnings

**All subagents should include self-learnings in their output.** Subagent conversations are invisible to the parent—only the final output is passed back. Any insights about process improvements get lost unless explicitly returned. (Note: resumable subagents partially mitigate this — you can resume to ask for clarification — but self-learnings should still be the primary mechanism.)

Instruct subagents to:
1. Run a brief `/learn` reflection before completing
2. Include a delimited `## Subagent Self-Learnings` section in their output
3. Document what worked, what was challenging, and suggested improvements

This enables the top-level `/learn` at the end of the main conversation to access subagent insights. See the supporting guides for the full output format template.

### Implementation Resources

Based on your decisions above, load the appropriate guide:

- **[Using Subagents](using-subagents.md)** - For general-purpose: Invocation syntax, best practices, **self-learning output format**, and usage patterns
- **[Creating Custom Subagents](custom-subagents.md)** - For custom: File structure, YAML frontmatter, **result communication with learnings**, and testing guide
- **[Subagents Overview](https://code.claude.com/docs/en/sub-agents.md)** - Official Claude Code documentation

## Resources

**Official Documentation** (fetch these at start of skill/command creation):
- [Agent Skills Overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) - Structure, YAML frontmatter, three-level loading architecture
- [Agent Skills Best Practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) - Conciseness, progressive disclosure, workflows, evaluation, anti-patterns
- [Claude Code Skills](https://code.claude.com/docs/en/skills.md) - Filesystem storage, allowed-tools, team sharing, activation
- [Claude Code Slash Commands](https://code.claude.com/docs/en/slash-commands.md) - Single-file commands, explicit invocation
- [Claude Code Subagents](https://code.claude.com/docs/en/sub-agents.md) - Custom subagent configuration

**Reference in This Repository**:
- **Skills** (auto-discovered): `write-interview-summary`, `search-notes`, `analyze-transcripts`, `create-hiring-project`
- **Commands** (explicit invocation): `start-of-day`, `end-of-day-closeout`, `learn`, `pre-compaction`
