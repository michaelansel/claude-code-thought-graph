# Update Path - Improving an Existing Skill

This document contains the steps specific to **updating an existing skill**. You're reading this because the skill already exists and needs improvements.

## 3b. Review Current Skill

**Read and analyze the existing skill**:
- Read the full SKILL.md file
- Read any supporting files in the skill directory
- Understand the current structure and purpose

**CHECKPOINT**: Ask the user what they want to update:
- What changes do you want to make to this skill?
- Are you fixing issues, adding features, or improving documentation?
- Do you want to validate it follows current best practices?

**Compare with best practices** (from step 1):
- Does the YAML frontmatter follow current standards?
- Is the description clear and includes both WHAT and WHEN?
- Does the process flow have proper CHECKPOINT markers?
- Is it using progressive disclosure effectively? (Only split when meaningful token savings)
- Are there opportunities for token optimization?

**CHECKPOINT**: Present your findings:
- List any deviations from best practices
- Suggest specific improvements
- Ask user which changes to prioritize

After user confirms which changes to make, **present the specific edits** you plan to implement:
- Show what content will change (old → new, or summary of additions)
- Be concrete enough that user can approve or reject each edit
- Do NOT proceed to edit files until user explicitly approves

Then **return to main skill and proceed to Step 5** (Design or Update the Process Flow).

---

# Update-Specific Guidance

When updating an existing skill, pay special attention to the following scenarios:

## Common Update Scenarios

**Adding new features**:
- Ensure new steps fit logically in the existing process flow
- Update the description if new trigger phrases are needed
- Add new sections without disrupting existing structure
- Test that existing functionality still works

**Fixing issues**:
- Identify root cause before making changes
- Consider if issue affects other skills with similar patterns
- Update troubleshooting section with learnings
- Test edge cases that exposed the issue

**Improving documentation**:
- Add missing CHECKPOINT markers where user input is needed
- Clarify ambiguous instructions
- Add examples for complex steps
- Ensure formatting consistency

**Updating for new best practices**:
- Review YAML frontmatter for current standards
- Check description includes both WHAT and WHEN
- Ensure progressive disclosure is used appropriately (only when meaningful token savings)
- Verify token efficiency optimizations

## Backward Compatibility

When updating skills:
- Avoid breaking changes to skill invocation patterns
- If changing the name field, update any references in other skills
- If changing the description significantly, test that triggers still work
- Document any breaking changes for users

## Testing Updates

For skill updates, test:
1. **Regression testing**: Existing functionality still works
2. **New functionality**: New features work as intended
3. **Trigger phrases**: Description changes don't break discoverability
4. **Integration**: Works correctly with other skills it references
