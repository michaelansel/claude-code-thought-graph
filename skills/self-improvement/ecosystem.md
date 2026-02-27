# Ecosystem Integration

How changes in one behavioral category cascade through the system.

## Four Categories (Quick Recap)

1. **Always Behaviors** — CLAUDE.md + .claude/rules/ — always active, loaded every session
2. **Reference** — cold storage directory — consulted when investigating problems
3. **Predefined Behaviors** — skills, tools, scripts — on demand or triggered
4. **Enforcements** — hooks, automation — run automatically without asking

## Impact Matrix

When you change one category, check these for cascade effects:

| You change... | Check for impact in... |
|---|---|
| **Always Behaviors** | Predefined Behaviors (do tools assume old behavior?), Enforcements (do hooks rely on old behavior?), Reference (document new pattern?) |
| **Reference** | Always Behaviors (should this become a principle?), Predefined Behaviors (should skills reference it?) |
| **Predefined Behaviors** | Always Behaviors (does tool rely on CLAUDE.md context?), Enforcements (needs auto-triggering?), Other tools (conflicts? overlaps?) |
| **Enforcements** | Always Behaviors (hook needs context to decide when to trigger?), Predefined Behaviors (what tools does hook call?), Other hooks (sequencing conflicts?) |

## Impact Levels

- **Always Behaviors changes**: HIGH — foundational, everything depends on these
- **Enforcement changes**: HIGH — hook bugs break sessions
- **Reference changes**: MEDIUM — rarely affect logic, mostly affect discovery
- **Predefined Behavior changes**: MEDIUM — usually self-contained

## Coordinated Update Strategy

### Updating Always Behaviors
1. Update CLAUDE.md or .claude/rules/ file
2. Check affected tools for changed assumptions
3. Check hooks for changed behavior
4. Document in session report
5. Test in next session
6. Add to cold storage if new pattern emerged

### Adding New Predefined Behaviors
1. Identify the need
2. Check what CLAUDE.md context it needs
3. Decide if auto-triggering (enforcement) is needed
4. Create via encoding-workflows.md
5. Document creation
6. Test in isolation, then in context

### Changing Enforcements
1. Identify trigger and timing
2. Check context dependencies (Always Behaviors needed)
3. Check what tools it calls (Predefined Behaviors)
4. Check sequencing with other hooks
5. Implement minimally and idempotently
6. Test thoroughly — hook bugs break sessions

## Comprehensive Update Checklist

- [ ] Identified which category is primary
- [ ] Listed all potentially affected categories
- [ ] Updated primary category
- [ ] Updated dependent categories in order
- [ ] Documented assumptions in code/comments
- [ ] Verified no conflicts with existing behaviors
- [ ] Tested in next session
- [ ] Updated cold storage if new pattern emerged

## Common Patterns

**Refining a Principle:**
1. Update CLAUDE.md with refined principle
2. Check all tools that reference this principle
3. Update tools with changed assumptions
4. Document in cold storage why principle was refined
5. Note in session report under self-assessment

**Adding a New Skill:**
1. Create skill (see encoding-workflows.md)
2. Consider if Always Behaviors should reference it
3. Consider if an enforcement should trigger it automatically
4. Test in next session with a real use case
5. Iterate if edge cases appear

**Updating Graph Handling:**
1. Update tg (core graph engine)
2. Check all tools that depend on tg
3. Document change in cold storage
4. Consider if hooks need updating
5. Verify no downstream breakage
