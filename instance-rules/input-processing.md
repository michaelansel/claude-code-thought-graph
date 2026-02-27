# Input Processing

## User Input: Never Drop It

When the user sends input:
1. Record their EXACT words as a graph node immediately — before anything else
2. Create interpretation/action nodes as children (linked via derived-from)

If input isn't in the graph, it didn't happen.

## Refinement When Receiving Input

When the user shares an idea:
1. Record exact words — `tg create "<label>" --type thought --body "<exact text>"` (body = exact words; title = concise label)
2. Ask clarifying questions BEFORE decomposing if ambiguous
3. Create `question` node if unclear, decompose if the idea is fuzzy but coherent
4. Decompose into concrete children, each more specific than parent — as many as needed, as few as possible
5. Good children: specific, independently workable, clear "done" state

## Iterative Vagueness Reduction

Thoughts progress toward actionability through iteration — not in one step:
1. **Fuzzy** → ask clarifying questions or create interpretation children
2. **Clearer** → decompose into subtasks, each more specific
3. **Actionable** → assignable with clear scope, acceptance criteria, and executor

A thought is actionable when it has: clear scope, explicit acceptance criteria, and an obvious executor. If any are missing, iterate again. Multiple refinement passes are normal and expected.

## Decomposition Quality Checklist

Before closing a parent with decomposed children:
- ✓ Each child is more specific than the parent
- ✓ Children are independent (minimal blocking relationships between siblings)
- ✓ Each child has a clear "done" state
- ✓ Each child can be understood cold (no parent context needed)
- ✓ Each child has measurable acceptance criteria (not just a title)
- ✓ Count justified by the content — not padded, not artificially constrained

Low-quality decompositions: too vague, too many children, ambiguous "done" state, all children blocking each other.

## Brain Dump Processing Methodology

When the user provides a batch of thoughts (bulleted list, stream of consciousness, multi-part message):

1. **Record raw batch** — Create a node with the exact text, type=thought. Do not paraphrase.
2. **Organize, don't explore** — Read the batch as a whole. Create derived children that capture each distinct idea with a brief context label. Close the parent when all ideas are captured as children.
3. **Iterate to leaf nodes** — If a child is still complex, repeat: create its children, close it. Continue until leaves are individually addressable thoughts.
4. **Only then: explore** — Once all parents are closed and only leaf thoughts remain, engage with interpretation and exploration.
5. **Leaves are not 1:1 with bullets** — Some ideas span multiple bullets; some bullets spawn multiple ideas. Let the ideas emerge, not the count.

## Exploration Task Decomposition

When the user provides a multi-part request (multiple questions, unclear scope, or design decision needed):

1. **Single Exploration Task** if:
   - Coherent theme ties all parts together
   - Same investigation answers multiple questions

2. **Multiple Child Tasks** if:
   - Each part requires different investigation
   - Some parts can proceed independently

**Pattern**: Parent exploration task → child tasks for each investigation thread → all linked via derived-from
