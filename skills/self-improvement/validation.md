# Validation Strategies

How to verify that behavioral changes actually work and have the intended effect.

## Always Behaviors (CLAUDE.md, .claude/rules/)

1. **Is the file committed to git?** — `git log -- CLAUDE.md`
2. **Is the file loaded in context?** — Verify next session, text appears in system context
3. **Is the principle being applied?** — Watch behavior in next 2-3 sessions; find an example of the principle guiding a decision
4. **Is the principle clear?** — Would someone else understand it? No ambiguity?

**Checklist:**
- [ ] File committed to git
- [ ] File appears in next session's system context
- [ ] Decision in next session reflects new principle
- [ ] Principle doesn't conflict with existing behaviors
- [ ] Principle is clear and unambiguous

## Reference (cold storage directory)

1. **Is the file discoverable?** — Can you find it via grep with relevant keywords?
2. **Is it in the index?** — Check the cold storage index files
3. **Is the content accurate?** — Matches what actually happened (no contradictions with graph/commits)
4. **Is it actually useful?** — Next time you face a related problem, consult it; does it help?

**Checklist:**
- [ ] File in correct location (cold storage directory)
- [ ] Appears in appropriate index
- [ ] Information is accurate (matches graph/commits)
- [ ] Scope is clear (what does this apply to?)
- [ ] Can navigate to related materials (links work)

## Predefined Behaviors (Skills, Tools, Scripts)

### Skills
- [ ] Skill runs without errors
- [ ] Output matches specification (all promised sections present)
- [ ] Edge cases handled gracefully (e.g., called with no nodes open)
- [ ] Output committed to git if applicable
- [ ] User gets clear feedback

### Python Tools
- [ ] Tool runs on real graph data (not just sample/development data)
- [ ] Output format matches specification
- [ ] Completes in expected time (<5s for graph ops)
- [ ] Handles large graphs (1000+ nodes) without memory issues
- [ ] Error handling works for invalid inputs
- [ ] Handles empty graph gracefully

### CLI Scripts
- [ ] `--help` works and is clear
- [ ] Argument validation works (rejects invalid args)
- [ ] Exit codes appropriate (0 for success, non-zero for failure)
- [ ] Handles missing/invalid arguments gracefully
- [ ] Error messages explain what went wrong

## Enforcements (Hooks)

**Safety first** — hook bugs break sessions.

- [ ] Hook fires at expected time (test across 3+ sessions)
- [ ] Hook is idempotent (same trigger = same result, safe to run multiple times)
- [ ] Hook enforces intended behavior consistently
- [ ] Hook handles errors gracefully (doesn't crash session)
- [ ] Hook execution is traceable (can verify it ran by checking results)
- [ ] Doesn't conflict with other hooks (test hooks in sequence)

## Testing Patterns

**Isolation first**: Test each component alone, then test in context with other components.

**Real-world testing**: Development data ≠ production. Always test with the actual graph.

**Change validation sequence:**
1. **Immediate** (same session) — Does it work right now? Any obvious errors?
2. **Next session** — Does the change persist after git commit/restart? Is it being applied?
3. **Integration** (2-3 sessions) — Unexpected side effects? Other behaviors still working?

## Validation Workflow

After implementing a behavioral change:
1. Commit the change
2. Immediate validation — does it work right now?
3. Next session — persistent? being applied?
4. Integration validation across next 2-3 sessions — stable? no regressions?
5. Document:
   - Worked as expected → add to cold storage patterns
   - Broke something → create issue node
   - Learned something unexpected → add to cold storage lessons
