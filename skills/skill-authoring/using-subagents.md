# Using General-Purpose Subagents

This guide covers how to use general-purpose subagents in your skills: invocation syntax, best practices, and real usage patterns from this repository.

**Prerequisites**: You've decided to use a general-purpose subagent (see SKILL.md for decision criteria).

## How to Invoke

Use the Task tool with `subagent_type: "general-purpose"`:

```markdown
Task(
  subagent_type: "general-purpose",
  description: "Brief task description (5-10 words)",
  prompt: "Detailed autonomous instructions for the subagent..."
)
```

**Key principles:**
1. Provide complete, autonomous instructions (subagents typically run once, but can be resumed for follow-up — see Pattern 8)
2. Specify expected output format clearly
3. Include all necessary context (file paths, search terms, constraints)
4. Default to Sonnet (inherit model); only specify `model: "haiku"` for simple, deterministic tasks
5. Request self-learnings in the output (see below)

## Capturing Subagent Learnings (CRITICAL)

**Problem**: Subagent conversations are invisible to the parent conversation—only the final output is visible. Any insights about process improvements, unexpected challenges, or skill refinements discovered during execution are lost.

**Solution**: Every subagent should run a brief `/learn` on itself before completing, and include those learnings in its output.

**Add this to your subagent instructions:**
```markdown
## Final Step: Complete and Report

1. Complete your assigned task
2. Run a brief `/learn` reflection: What worked well? What was harder than expected? What would improve this process?
3. Return your output in this format:

---
## Task Output
[Your normal task deliverables here]

---
## Subagent Self-Learnings
<!-- For use in top-level /learn at end of main conversation -->
- **What worked well**: [observations]
- **What was challenging**: [difficulties encountered]
- **Suggested improvements**: [to skill instructions, approach, or tooling]
- **Patterns discovered**: [useful patterns for similar future tasks]
---
```

**Why this matters:**
- Enables continuous improvement of skills based on real execution experience
- Surfaces issues that would otherwise be invisible to the parent conversation
- Provides fodder for the top-level `/learn` at the end of the main conversation
- Captures learnings while context is fresh (before subagent context is discarded)

**For skill authors**: When writing subagent instructions in your skill, always include this final step pattern. The self-learnings section uses a delimiter so the parent conversation can easily identify and aggregate them for the top-level `/learn`.

## Usage Patterns from This Repository

## Pattern 1: Complex Preparation Work (✅ Exemplary Pattern)

**From**: [write-interview-summary](../write-interview-summary/SKILL.md:36-47)

**Use case**: Delegating multi-step setup work that involves searching, file creation, validation, and decision-making.

**Implementation**:
```markdown
### 1. Prepare Interview Context (Agent)

Invoke the setup agent using the Task tool with `subagent_type: "general-purpose"` to handle all preparation work.

**Agent Instructions:**
Pass the contents of [setup_agent_instructions.md](setup_agent_instructions.md) along with the candidate name and any project context the user has provided.

**What the agent will do:**
- Search for the candidate's interview notes file
- Create interview notes if needed (extract from journal + transcript)
- Locate all required context documents (job description, resume, briefs)
- Return a structured report with file paths and status
```

**Why this works:**
- ✅ Offloads variable-scope work (searching across unknown project structure)
- ✅ Keeps main context clean during exploratory file operations
- ✅ Agent instructions detailed in separate file (102 lines - progressive disclosure)
- ✅ Clearly specifies expected output format with example
- ✅ Uses general-purpose (not custom) because instructions are skill-specific
- ✅ No model specified - inherits Sonnet for decision-making capability
- ✅ Standard tool access sufficient (no restrictions needed)

**Key insights**:
- Instruction length (100+ lines) doesn't require custom subagent if skill-specific
- General-purpose works excellently for complex, variable-scope preparation
- Inheriting model (Sonnet) appropriate for tasks with decision points
- This is a **reference implementation** for complex preparation work

## Pattern 2: Research and Data Gathering

**From**: [create-job-description](../create-job-description/SKILL.md:78-94)

**Use case**: Researching external information to inform content creation.

**Implementation**:
```markdown
**Ask user if they want competitive research:**
- "Would you like me to research similar roles at other companies to understand competitive positioning and market standards?"

**If yes, use Task tool with subagent_type: "general-purpose":**

Provide the subagent with:
- Role title and level
- Security team focus area
- Instructions to:
  - Search for 3-5 similar job postings from companies like Google, AWS, Stripe, Datadog, or similar tech companies
  - Identify common requirements, skills, and activities
  - Note how they position the role and sell the opportunity
  - Look for differentiation opportunities for Lambda
  - Summarize findings: What's standard? What's unique? What gaps exist?
```

**Why this works:**
- User controls whether research happens (optional checkpoint)
- Detailed instructions ensure focused research
- Prevents main context from filling with competitor job descriptions
- Subagent synthesizes findings before returning

**Key insight**: Use subagents for optional research paths that would consume significant context.

## Pattern 3: Custom Subagent with Dual Modes

**From**: [search-notes](../search-notes/SKILL.md:22-59)

**Use case**: Reusable search capability with different output formats.

**Implementation**:
```markdown
Invoke the search-notes subagent using the Task tool with `subagent_type: "search-notes"`.

### Summary Mode (Default)
Use when you want synthesized information and summaries.

Task(
  subagent_type: "search-notes",
  description: "Search for candidate interviews",
  prompt: "Find all interviews for the D&R Manager role and compare the candidates"
)

Returns: Synthesized findings with excerpts and clickable file references.

### File Reference Mode
Use when you need to read the full files yourself for detailed analysis.

Prefix your prompt with `[FILE_REFERENCES]`:

Task(
  subagent_type: "search-notes",
  description: "Find interview files",
  prompt: "[FILE_REFERENCES] Find all interview notes for the D&R Manager role"
)

Returns: Just file paths with brief descriptions (no synthesis).
```

**Why this works:**
- Custom subagent provides domain-specific capability (searching notes repo)
- Two modes serve different needs: quick answers vs. detailed analysis
- Simple prefix-based mode switching
- Reusable across multiple skills

**Key insight**: Custom subagents are valuable when you need specialized, reusable capabilities with consistent behavior.

## Pattern 4: Thoroughness Control

**From**: [analyze-transcripts](../analyze-transcripts/SKILL.md:42-49)

**Use case**: Allowing users to control search depth/exhaustiveness.

**Implementation**:
```markdown
# Fast Mode (default)
Task(subagent_type: "analyze-transcripts",
     prompt: "Find all meetings in October about SecEng hiring")

# Thorough Mode (when user says "thorough", "comprehensive", etc.)
Task(subagent_type: "analyze-transcripts",
     prompt: "Do a thorough search for meetings in October about SecEng hiring")
```

**Why this works:**
- Simple keyword ("thorough") changes behavior
- Subagent handles mode detection internally
- Balances speed vs. completeness based on user needs
- No complex mode parameters needed

**Key insight**: Natural language mode selection is more user-friendly than explicit parameters.

## Pattern 5: Model Selection for Cost Optimization

**From**: Multiple skills using general-purpose subagent

**Use case**: Reducing costs for straightforward tasks.

**Implementation**:
```markdown
Task(
  subagent_type: "general-purpose",
  model: "haiku",  # Fast and cost-effective for simple tasks
  description: "Locate project files",
  prompt: "Find the job description and resume files in the project folder. Return their paths."
)
```

**Why this works:**
- Haiku is sufficient for file searches, simple data extraction
- Significantly reduces cost for high-frequency operations
- Faster response times
- Save Sonnet/Opus for complex reasoning tasks

**Key insight**: Specify `model: "haiku"` for straightforward subagent tasks to optimize cost and speed.

## Pattern 6: Context Isolation

**From**: [learn](../learn/SKILL.md) skill updating guidance files

**Use case**: Preventing current conversation context from influencing outputs that should be general-purpose.

**Implementation**:
```markdown
# Problem: Updating guidance in main conversation risks overfitting to current context

# Solution: Use subagent with only the specific change instructions
Task(
  subagent_type: "general-purpose",
  description: "Update guidance file with new pattern",
  prompt: """
Update /path/to/guidance.md:
- Add pattern: [specific pattern description]
- Location: After section X
- Format: Follow existing pattern structure

Do not reference the current conversation or specific examples from this session.
Keep the guidance general and applicable to all future use cases.
"""
)
```

**Why this works:**
- ✅ Subagent receives only the change instructions, not conversation history
- ✅ Prevents specific conversation details from leaking into general guidance
- ✅ Ensures updates remain broadly applicable
- ✅ Maintains quality of reusable documentation
- ✅ Works even when main conversation has extensive context about one specific case

**Key insight**: Use subagents not just for delegation, but for deliberate context isolation when you need outputs that shouldn't be influenced by the current conversation's specifics.

## Pattern 7: Instruction File Reference (Pass-by-Reference)

**From**: [write-interview-summary](../write-interview-summary/SKILL.md:289-306) fact-check subagent

**Use case**: Providing detailed instructions to a subagent without loading them into the main conversation context.

**The Problem**:
When you have a large instruction file (100+ lines) for a subagent, there are two ways to provide it:

1. **Pass-by-value** (loads into main context): "Pass the contents of [instructions.md] to the subagent"
2. **Pass-by-reference** (stays in subagent context): "Tell the subagent to read [instructions.md] itself"

Pass-by-value wastes main conversation context because the full instruction file gets loaded into your context before being passed to the subagent. Pass-by-reference keeps the instructions only in the subagent's context.

**Implementation**:
```markdown
### Bad: Pass-by-value (wastes main context)
Use the Task tool with `subagent_type: "general-purpose"` and provide:
1. The summary text to fact-check
2. All source materials
3. **The complete instructions from** [fact_check_instructions.md](fact_check_instructions.md)
   # ^ This loads 400+ lines into main conversation before passing to subagent

### Good: Pass-by-reference (saves main context)
Use the Task tool with `subagent_type: "general-purpose"` and provide:
1. The summary text to fact-check
2. All source materials
3. **Instruction to read**: Tell the subagent to first read and follow the instructions in `/absolute/path/to/fact_check_instructions.md`
   # ^ Subagent reads the file itself; instructions stay in subagent context only
```

**Why this works:**
- ✅ Large instruction files don't consume main conversation context
- ✅ Subagent gets full instructions in its own context
- ✅ Main conversation stays focused on orchestration, not instruction details
- ✅ Easier to update instructions (just edit the file, no skill change needed)

**When to use pass-by-reference:**
- Instruction file is large (50+ lines)
- Instructions are stable and don't need per-invocation customization
- You're invoking the subagent multiple times in one conversation

**When pass-by-value is still appropriate:**
- Instructions are short (<50 lines)
- You need to dynamically modify instructions based on conversation context
- The file path might not be accessible to the subagent

**Key insight**: For large, stable instruction files, tell the subagent to read the file itself rather than passing the contents. This is analogous to pass-by-reference vs pass-by-value in programming.

## Pattern 8: Resumable Subagents (Follow-Up Conversations)

**Use case**: When a subagent's output needs clarification, refinement, or follow-up — without re-explaining the full context.

**Mechanism**: Every Task tool invocation returns an `agentId` in its output. You can pass this ID via the `resume` parameter to continue the conversation with that subagent, which retains its full prior context (files read, reasoning performed, work completed).

**Implementation**:
```markdown
# Initial invocation
Task(
  subagent_type: "general-purpose",
  description: "Analyze authentication flow",
  prompt: "Review the auth module and identify potential improvements..."
)
# Returns output + agentId: "abc1234"

# Follow-up (subagent retains full context from above)
Task(
  resume: "abc1234",
  prompt: "You mentioned a race condition in the token refresh. Can you elaborate on the specific scenario and suggest a fix?"
)
```

**When to use:**
- Subagent self-learnings mention something interesting but vague — resume to get specifics
- Edit subagent's change wasn't quite right — resume with targeted correction instead of spawning a new agent
- Investigation subagent found something worth exploring deeper
- `/learn` needs to clarify a subagent's observations from earlier in the conversation

**When NOT to use:**
- As a substitute for clear initial instructions (write good prompts first)
- For routine follow-ups that could be anticipated upfront (add them to the initial prompt)
- When the subagent's context is no longer relevant (spawn fresh instead)

**Gotchas:**
- **Resumed subagents don't see file updates.** They retain their prior context, not live file access. If files were edited after the initial invocation, explicitly tell the resumed subagent to re-read them: `"The files have been updated. Please re-read [paths] before responding."`
- **Scope your follow-up clearly.** Resumed subagents still need to know what you're trying to accomplish. A vague "any suggestions?" will get a vague answer. A specific "You mentioned X — elaborate on the scenario and suggest a fix" gets actionable output.

**Key insight**: Resume enables iterative subagent workflows. The parent conversation acts as orchestrator — reviewing subagent output, getting user feedback, then resuming with targeted follow-up. This is especially powerful for the `/learn` command, which can resume subagents from the main conversation to clarify their self-learnings.

## Common Invocation Patterns

### Basic Invocation
```markdown
Task(
  subagent_type: "general-purpose",
  description: "Brief task description",
  prompt: "Detailed instructions..."
)
```

### With Model Selection
```markdown
Task(
  subagent_type: "general-purpose",
  model: "haiku",
  description: "Simple file search",
  prompt: "Find and list all *.md files in the project"
)
```

### Custom Subagent
```markdown
Task(
  subagent_type: "search-notes",
  description: "Search notes repository",
  prompt: "Find all interview notes from October 2024"
)
```

### With Mode Control
```markdown
Task(
  subagent_type: "analyze-transcripts",
  description: "Search meeting transcripts",
  prompt: "Do a thorough search for discussions about hiring process improvements"
)
```

### Resuming a Previous Agent
```markdown
# After a previous Task returned agentId: "abc1234"
Task(
  resume: "abc1234",
  prompt: "You mentioned X in your output. Can you elaborate on that?"
)
# Agent resumes with full prior context — no need to re-explain what it already knows
```

## Anti-Patterns to Avoid

### ❌ Vague Instructions
```markdown
Task(
  subagent_type: "general-purpose",
  prompt: "Look for the files"  # What files? Where? What to do with them?
)
```

### ❌ Missing Output Format
```markdown
Task(
  subagent_type: "general-purpose",
  prompt: "Search for job descriptions and analyze them"
  # How should results be formatted? What analysis is needed?
)
```

### ❌ Using Subagent for Simple Tasks
```markdown
# Don't do this:
Task(
  subagent_type: "general-purpose",
  prompt: "Read the file at /path/to/file.md"
)

# Just do this directly:
Read(file_path: "/path/to/file.md")
```

### ❌ Not Preserving Context When Needed
```markdown
# Don't delegate if you need to iterate with user:
Task(
  subagent_type: "general-purpose",
  prompt: "Draft a job description and refine it with the user"
)
# Subagents run autonomously - can't interact with user directly
# However, the PARENT can resume subagents based on user feedback (see Pattern 8)
```

## When to Use Each Pattern

| Pattern | Use When | Don't Use When |
|---------|----------|----------------|
| **Complex Preparation** | Multi-step setup, unpredictable scope | Single file operation |
| **Research/Data Gathering** | External research, synthesis needed | Simple fact lookup |
| **Custom Subagent** | Reusable capability, specialized domain | One-off task |
| **Thoroughness Control** | User needs speed/depth trade-off | Fixed requirements |
| **Model Selection** | Simple, high-frequency operations | Complex reasoning needed |
| **Context Isolation** | Updating general guidance, preventing context leakage | Conversation-specific outputs acceptable |
| **Pass-by-Reference** | Large instruction files (50+ lines), stable instructions | Short instructions, dynamic customization needed |
| **Resumable Subagents** | Output needs clarification, iterative refinement, or deeper exploration | Initial invocation was complete and self-contained |

## Quick Decision Guide

**Ask yourself:**

1. **Is this a single, simple operation?** → Don't use subagent, use tool directly
2. **Will I need to iterate with the user?** → Handle in main conversation, or use subagent + `resume` for parent-mediated iteration (see Pattern 8)
3. **Is the scope unpredictable or variable?** → Use general-purpose subagent
4. **Will multiple skills use this exact capability?** → Consider custom subagent
5. **Is this just reading a file?** → Use Read tool directly
6. **Does this involve research/synthesis with decisions?** → Use general-purpose subagent (default Sonnet)
7. **Is this simple, deterministic, no decisions?** → Use subagent with `model: "haiku"`
8. **Did a subagent's output need clarification or refinement?** → Resume it with `resume: "agentId"` (see Pattern 8)

## Documentation References

- [Subagents Overview](https://code.claude.com/docs/en/sub-agents.md)
- [Creating Custom Subagents](custom-subagents.md)
- [Common Workflows - Delegation Patterns](https://code.claude.com/docs/en/common-workflows.md)
