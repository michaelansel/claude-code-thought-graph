# Graph Reference

## CLI Quick Reference

- `tg ready` — Unblocked work, sorted by priority
- `tg create "Title" --type task --priority 2 --body "..."` — Create node (body required; use `--body-file <path>` or `--no-body` to skip)
- `tg close <id> --reason "done"` — Close a node
- `tg show <id>` — Show node details + edges
- `tg show <id> --children` — Show nodes derived from this node
- `tg list [--type T] [--status S] [--priority P] [--label L]` — Filter nodes
- `tg update <id> [--priority P] [--type T] [--title "..."] [--body "..."] [--body-file <path>]` — Update node
- `tg link <from> <to> --rel R` — Add edge (derived-from, blocks, related-to, parent-of)
- `tg unlink <from> <to> --rel R` — Remove edge
- `tg log [<id>]` — Event history

Add `--json` to read commands (`ready`, `show`, `list`, `log`) for machine-parseable output. Not supported on write commands (`create`, `close`, `link`, `update`). Priorities: 0 (highest) to 3 (lowest), default 3.

## Priority Tiers

Priority encodes **urgency** — when this work should happen, not just relative rank:

| Priority | Tier | Meaning |
|----------|------|---------|
| P0 | Interrupt | Drop everything — session-critical or blocking other work |
| P1 | Active | Current session work — what you're doing now |
| P2 | Next | Upcoming sessions — scheduled, not urgent |
| P3 | Backlog | Someday/maybe — low urgency, long tail |

**Default**: P3. Assign P1 for session work, P0 only for true interrupts.

**Priority cascade rule**: When you change a node's priority, immediately assess whether its children (derived-from, parent-of) should also be updated. Apply updates if inconsistent. Do this at the moment of change, not as a separate pass.

## Node Types

- **thought** — raw input, needs refinement (default)
- **task** — actionable, clear enough to execute
- **question** — the agent never works on this directly. The `blocks` edge creates suppression behavior (optional — a question can exist without blocking). Non-blocking questions are valid (informational, not gating).
- **awaiting** — waiting on an external condition (excluded from ready queue; closed by background process when condition is met; use `blocks` to suppress dependents until condition met).

## Relationship Types

- **derived-from** — provenance (child derived from parent; "this came from that idea")
- **blocks** — directional dependency (from blocks to); use for structural gating between tasks, not just question nodes
- **related-to** — bidirectional link
- **parent-of** — containment ("this owns these work items"); use for formulas (parent-of each step), epics (feature parent-of tasks), and session structures. Different from derived-from: a formula step *belongs to* the formula, it didn't *derive* from it.

## Ideas as DAGs

Every idea is the top of a DAG of exploration threads:

```
idea_node (canonical input, status: open)
  ├── thread_1 (derived-from, closed: "thread explored")
  ├── thread_2 (derived-from, closed: "thread explored")
  ├── question_node (blocks idea, open: awaiting feedback)
  └── thread_3 (derived-from, open: actively exploring)
```

1. **Canonical node**: Original idea from the user. All refinements are `derived-from` children.
2. **Threads**: Each exploration is a child node — open when exploring, closed with reason when done.
3. **Waiting for feedback**: Create a `question` node that `blocks` the idea. Close all work children with "done thinking." Idea retreats from ready queue (question is not in ready queue; blocker suppresses the idea too).
4. **When feedback arrives**: Process it, close the question, idea re-enters ready queue.

**Ready queue**: all open nodes that are not blocked by an open node. Questions appear in the ready queue but the agent never works on them directly — they need human input. A question with a `blocks` edge suppresses the blocked node; without a blocks edge, the question is visible but doesn't gate anything.

## Canonical vs. Derived Ideas

"When is something a new idea vs. a contribution to an existing idea?"

A thought is **canonical** (new idea, gets its own node) when it:
- Answers a strategic question independently (doesn't need a parent to make sense)
- Can be executed/implemented without parent context
- Has a distinct outcome (a new feature, capability, or decision)

A thought is **derived** (contribution, child of existing) when it:
- Elaborates or refines a single existing idea
- Provides research/detail to support a decision already in the graph
- Is a decomposition step of a known parent

When in doubt: if it could stand alone as its own idea report, it's canonical.

## Querying Relationships

To find children of a node:
1. `tg show <parent_id> --json` — get node + edges
2. Extract edges with `rel_type="derived-from"` and `to_id=parent_id`
3. Fetch each child: `tg show <child_id> --json`

Don't parse `tg list` for edges — list doesn't include edge data.

## Closing Sources on Decomposition

**When to close the parent immediately:**
- Parent's sole purpose was decomposition (a container thought broken into children)
- All children have been created
- There's no pending decision or open question on the parent itself

**When to keep the parent open:**
- Parent is an idea awaiting feedback (awaiting a gate, double diamond)
- Parent is the decision point itself — it represents an open question, not just a container

**Rule:** If you created children and the parent's job is done, close it. Open parents add noise to the ready queue. Close reason: `"decomposed to [child IDs]: [brief description]"`

## Parent Closability Check

After closing a thought's children, immediately check if the parent can be closed too:

```bash
# Check child status after decomposing a parent
tg show <parent_id> --json | python3 -c "
import json, sys
d = json.load(sys.stdin)
children = [e['from_id'] for e in d.get('edges', []) if e['rel_type'] == 'derived-from' and e['to_id'] == d['id']]
print(f'Children: {len(children)} total')
"
# Then check each child status — if all closed, close the parent too
```

**Pattern**: `tg close <parent> --reason "All N children closed. [brief description]"`

## Orphaned Leaf Check on Parent Closure

**The reverse problem:** When a parent concept is closed, its child leaf nodes may still appear in the ready queue. These are "orphaned leaves."

**When to run:** After closing any concept/exploration node.

**Decision rule:**
- Open leaf, parent closed as "encoded/done" → close with reason `"orphaned leaf: parent [X] closed as [reason], no independent value"`
- Open node with its own children → NOT a leaf — leave it alone.

## Title vs. Body (Anti-Pattern: Title-as-Body)

**The title is a label. The body is the content.**

| Field | Purpose | Length |
|-------|---------|--------|
| `title` | Concise label — what this node is | ≤80 chars |
| `body` | Full content — reasoning, details, exact words | Any length |

**Rule**: If you have more than ~80 chars of content, it goes in the body.

## Safety Rule

**Never edit `graph/events.jsonl` directly.**
- ✅ ALWAYS use `tg` commands for all graph operations
- ❌ Direct editing corrupts JSONL format
- Direct edits bypass integrity checks and can cause file corruption
