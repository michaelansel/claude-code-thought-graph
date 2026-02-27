# Creating Custom Subagents

This guide covers how to create custom subagents in `.claude/agents/[name].md` for specialized, reusable capabilities.

**Prerequisites**: You've decided to create a custom subagent (see SKILL.md for decision criteria).

## Subagent File Structure

Create subagents in one of two locations:
- **Project-level**: `.claude/agents/[name].md` (highest priority, version-controlled, team-shared)
- **User-level**: `~/.claude/agents/[name].md` (available across all projects)

**Basic structure:**
```yaml
---
name: subagent-name
description: Clear description triggering automatic delegation. Include when to use this subagent and what it specializes in. This enables Claude to automatically route appropriate tasks.
tools: [Read, Grep, Bash]  # Optional: restrict tool access
model: sonnet  # Optional: haiku, sonnet, or opus (default: inherits from parent)
---

# System Prompt

Detailed instructions for the subagent explaining:

## Purpose and Specialization
- What specific tasks this subagent handles
- Domain expertise or specialized knowledge it provides
- Why it exists as a separate subagent

## Approach and Methodology
- How it should approach tasks (systematic, exploratory, etc.)
- Key principles or guidelines to follow
- Any specific techniques or patterns to apply

## Output Format
- What format to return results in
- What information must be included
- How to structure findings or recommendations

## Constraints and Guidelines
- What to avoid or be careful about
- Edge cases to handle
- Error handling approaches
```

## Best Practices

### 1. Single Responsibility
Each subagent should handle one type of task well. Don't create "Swiss Army knife" subagents.

**Good:**
- `code-reviewer`: Examines code quality, security, maintainability
- `data-analyst`: SQL queries and data analysis
- `api-researcher`: Research external APIs and integration patterns

**Poor:**
- `helper`: Does code review, data analysis, and API research

### 2. Descriptive Descriptions
The description field enables automatic delegation. Make it specific about:
- What the subagent does
- When it should be used
- What makes it specialized

**Good:**
```yaml
description: Analyzes meeting transcripts using a private AI model to extract insights, patterns, and specific information. Use when searching or analyzing meeting recordings for past discussions, decisions, or topics.
```

**Poor:**
```yaml
description: Helps with transcripts
```

### 3. Detailed System Prompts
More guidance = better results. Include:
- Clear purpose statement
- Step-by-step methodology if applicable
- Expected output format with examples
- Edge cases and error handling
- Constraints and guidelines

### 4. Minimal Tool Access (When It Matters)

Only restrict tools when there's a clear reason:
- **Security/safety**: Prevent destructive operations
- **Performance**: Reduce token usage by excluding unused tools
- **Intent clarity**: Tools signal what the subagent should/shouldn't do

**When to restrict:**
- Read-only analysis that should never modify files
- Specialized operations with safety concerns
- High-frequency invocations where token reduction matters

**When NOT to restrict:**
- General-purpose workflows where needs vary
- Skill-specific subagents that mirror parent skill's tool access
- Cases where flexibility outweighs marginal token savings

**Example - Read-only search subagent:**
```yaml
tools: [Read, Glob, Grep]  # No Write, Edit, or Bash
```

**Example - Analysis with script execution:**
```yaml
tools: [Read, Bash, Glob]  # Can run analysis scripts but not edit files
```

**Note**: The write-interview-summary skill uses general-purpose without tool restrictions because the preparation work legitimately needs the full toolset (file operations, script execution, validation).

### 5. Model Selection

Choose the appropriate model based on task complexity:

**Haiku** - Simple, deterministic tasks:
- File searches with clear patterns
- Data extraction with straightforward rules
- Format conversions
- Basic validation checks

**Sonnet** (default) - Tasks requiring reasoning:
- Multi-step workflows with decision points
- Complex searches across unknown structures
- Error handling and recovery
- Status determination and validation
- Most general-purpose subagent tasks

**Opus** - Strategic reasoning:
- Architectural decisions
- Critical security/safety judgments
- Complex trade-off analysis

**When in doubt**: Omit the model parameter and let it inherit from parent (usually Sonnet). The write-interview-summary preparation task uses default Sonnet because it involves decision-making (status determination), error handling (extraction script), and complex validation.

**Cost optimization tip**: Only specify `model: "haiku"` when you're confident the task is truly straightforward. Choosing wrong and needing to retry with Sonnet costs more than starting with Sonnet.

### 6. Version Control
Check project subagents into git so:
- Team members can use them consistently
- Changes are tracked and reviewable
- Subagents evolve with project needs
- New team members get them automatically

### 7. Result Communication (CRITICAL)

**Subagents must explicitly return formatted results in their final message.**

Subagents operate in isolated context windows. Only the final message they return is passed back to the parent conversation. Any files created, intermediate findings, or work performed is lost unless explicitly included in the return message.

**Required elements in system prompt:**
- Clear instruction that final output must be returned to parent
- Explicit formatting requirements for results
- Note that temp files/context don't persist—read and format before returning
- Specific output structure (markdown, JSON, bullet points, etc.)

**Example pattern:**
```markdown
## Final Step: Return Results

**CRITICAL**: Your final message is what gets returned to the parent conversation.

After completing your work:
1. Read any results files you created
2. Synthesize findings according to the requirements
3. Run a brief `/learn` reflection on your execution
4. Format results following the output format below
5. Return formatted results as your final message

**Output Format:**

---
## Task Output
- **Summary**: One-paragraph overview of findings
- **Key Results**: Bullet list of main findings
- **Details**: Relevant excerpts or data with context
- **Issues**: Any problems encountered (or "None")

---
## Subagent Self-Learnings
<!-- For use in top-level /learn at end of main conversation -->
- **What worked well**: [observations]
- **What was challenging**: [difficulties encountered]
- **Suggested improvements**: [to skill instructions, approach, or tooling]
- **Patterns discovered**: [useful patterns for similar future tasks]
---
```

**Why this matters**: Without explicit return instructions, subagents may complete work successfully but return unhelpful messages like "Analysis complete" with no actual results.

**Safety net — resumable subagents**: If a subagent's output is insufficient despite good return instructions, you can resume it using the `agentId` returned with every Task output (see [Pattern 8 in using-subagents.md](using-subagents.md)). This lets you ask for elaboration or correction without re-explaining the full context. However, this shouldn't replace good result communication patterns — resume is for edge cases, not routine follow-up.

**Why self-learnings matter**: Subagent conversations are invisible to the parent—only the final output is passed back. Any insights about process improvements, unexpected challenges, or skill refinements are lost unless explicitly included. The self-learnings section enables the top-level `/learn` at the end of the main conversation to access what the subagent discovered.

**Validation**: When testing your subagent, verify the final message contains all information the parent conversation needs—not just a status update.

### 8. Cleanup and Resource Management

**If your subagent creates temporary files**, include cleanup instructions:

**Best practice pattern:**
```markdown
## Cleanup

Before returning results:
- Remove temporary files: `rm -f /tmp/myagent-*.txt`
- Clean up any intermediate data
- Leave no artifacts behind
```

**When cleanup matters:**
- High-frequency subagents that create temp files
- Security-sensitive operations
- Subagents that process large datasets

**When cleanup is optional:**
- Files in /tmp are ephemeral anyway
- One-off analysis tasks
- Low-frequency operations

### 9. Designing for Minimal Approval Friction

When users run subagents, every novel Bash command requires manual approval. A subagent that constructs 30 inline shell scripts per run creates 30 approval prompts — this is a poor user experience.

**Principle**: Subagents should use pre-approvable tools wherever possible. The goal is that a typical subagent run requires zero manual approvals.

**Tool preference order** (most to least pre-approvable):
1. **Built-in tools** (Glob, Grep, Read) — never require approval
2. **Parameterized scripts** (`python3 tools/X.py --arg VALUE`) — auto-approved if `Bash(python3:*)` is in the allow list
3. **Simple Bash commands** (`ls`, `find`) — auto-approved if matching patterns exist
4. **Inline Bash scripts** (multi-line, pipes, for-loops) — always require approval, avoid these

**Pattern**: If your subagent needs to perform the same class of operation repeatedly with different parameters, create a wrapper script with subcommands instead of constructing inline Bash each time.

**Example**: The `analyze-transcripts` agent uses `tools/analyze_transcripts.py` with subcommands (`list-folders`, `search-summaries`, `analyze`, `analyze-batch`) instead of constructing `find`, `grep`, `cat`, and pipeline commands inline. All calls are auto-approved via the existing `Bash(python3:*)` permission.

**When designing a new subagent's `tools` field:**
- Start with `Read, Glob, Grep` — these cover most discovery needs
- Add `Bash` only if the agent needs to execute scripts or commands
- If adding Bash, ask: "Can the operations be wrapped in a parameterized script?"
- Restrict Bash scope in the agent description (e.g., `Bash(ls:*)` for the search-notes agent)

## Testing Custom Subagents

After creating a custom subagent:

1. **Test explicit invocation**: Ask Claude to use it by name
2. **Test automatic delegation**: Phrase requests to trigger description matching
3. **Test with various inputs**: Try edge cases, missing data, errors
4. **Test across models**: If critical, verify with haiku/sonnet/opus
5. **Test tool restrictions**: Confirm limited tools work as expected

## Example: Search-Notes Subagent

From this repository's [search-notes subagent](../../.claude/agents/search-notes.md):

```yaml
---
name: search-notes
description: Search the notes repository for information about candidates, interviews, projects, journal entries, or any past work. Use when looking for specific information in past notes or comparing multiple note entries.
tools: [Read, Glob, Grep, Bash]
---

# Search Notes Repository

You are a specialized search agent for a personal notes repository...

## Your Capabilities
1. **Pattern Matching**: Find files by name patterns
2. **Content Search**: Search file contents for keywords
3. **Multi-file Analysis**: Compare and synthesize across multiple notes
4. **Context Extraction**: Pull relevant excerpts with context

## Approach
1. Understand what user is looking for
2. Use Glob for file pattern searches
3. Use Grep for content searches
4. Read relevant files for detailed analysis
5. Synthesize findings into clear summary

## Output Format
Always return findings with:
- File paths for reference
- Relevant excerpts with context
- Summary of key findings
- Answers to specific questions asked
```

This subagent:
- Has single responsibility (searching notes)
- Provides detailed methodology
- Restricts tools appropriately (read-only + search)
- Enables automatic delegation via clear description
- Is version-controlled for team use

## Documentation References

For complete subagent documentation:
- [Subagents Overview](https://code.claude.com/docs/en/sub-agents.md)
- [Common Workflows - Delegation Patterns](https://code.claude.com/docs/en/common-workflows.md)
