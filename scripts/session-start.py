#!/usr/bin/env python3
"""thought-graph SessionStart hook — inject ready queue + maintain symlinks."""
import json
import os
import subprocess
import sys


PLUGIN_ROOT = os.environ.get("CLAUDE_PLUGIN_ROOT",
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INSTANCE_ROOT = os.getcwd()
TG = os.path.join(PLUGIN_ROOT, "tg")


def ensure_symlinks():
    """Check and fix symlinks. Returns (fixed, injected_content) where injected_content
    is the rules content to inject if the rules symlink was broken/missing."""
    injected = []

    # 1. tg CLI symlink
    tg_link = os.path.join(INSTANCE_ROOT, "tg")
    tg_target = TG
    needs_fix = False
    if os.path.islink(tg_link):
        current = os.readlink(tg_link)
        if current != tg_target:
            needs_fix = True
    elif not os.path.exists(tg_link):
        needs_fix = True
    if needs_fix:
        try:
            if os.path.islink(tg_link):
                os.unlink(tg_link)
            os.symlink(tg_target, tg_link)
        except Exception:
            pass

    # 2. rules directory symlink
    rules_dir = os.path.join(INSTANCE_ROOT, ".claude", "rules")
    rules_link = os.path.join(rules_dir, "thought-graph-plugin")
    rules_target = os.path.join(PLUGIN_ROOT, "instance-rules")
    rules_needs_fix = False
    if os.path.islink(rules_link):
        current = os.readlink(rules_link)
        if current != rules_target or not os.path.exists(rules_link):
            rules_needs_fix = True
    elif not os.path.exists(rules_link):
        rules_needs_fix = True

    if rules_needs_fix:
        try:
            os.makedirs(rules_dir, exist_ok=True)
            if os.path.islink(rules_link):
                os.unlink(rules_link)
            os.symlink(rules_target, rules_link)
            # Inject rules content as fallback for this session (rules loaded before hooks)
            instance_rules_dir = os.path.join(PLUGIN_ROOT, "instance-rules")
            if os.path.isdir(instance_rules_dir):
                for fname in sorted(os.listdir(instance_rules_dir)):
                    if fname.endswith(".md"):
                        fpath = os.path.join(instance_rules_dir, fname)
                        try:
                            with open(fpath) as f:
                                content = f.read()
                            injected.append(f"## thought-graph-plugin/{fname}\n\n{content}")
                        except Exception:
                            pass
        except Exception:
            pass

    return injected


def get_ready_items():
    """Return list of ready (unblocked) items from the graph."""
    try:
        result = subprocess.run(
            ["python3", TG, "ready", "--json"],
            cwd=INSTANCE_ROOT, capture_output=True, text=True, check=False
        )
        items = json.loads(result.stdout)
        return items if isinstance(items, list) else []
    except Exception:
        return []


def main():
    # Parse stdin (ignore errors — this hook is informational only)
    try:
        raw = sys.stdin.read()
        data = json.loads(raw) if raw.strip() else {}
    except Exception:
        data = {}

    try:
        # Ensure symlinks are valid
        injected_rules = ensure_symlinks()

        items = get_ready_items()

        if not items:
            context = "Graph queue is empty — no ready work. Check for blocked items or create new tasks."
        else:
            # Group by priority
            by_priority = {}
            for item in items:
                p = item.get("priority", 3)
                by_priority.setdefault(p, []).append(item)

            lines = [f"READY QUEUE ({len(items)} items):"]
            for p in sorted(by_priority.keys()):
                group = by_priority[p]
                label = {0: "P0 CRITICAL", 1: "P1 HIGH", 2: "P2 MEDIUM", 3: "P3 LOW", 4: "P4 BACKLOG"}.get(p, f"P{p}")
                lines.append(f"\n{label} ({len(group)} items):")
                for item in group[:5]:  # Max 5 per priority level
                    lines.append(f"  {item['id']}: {item['title']}")
                if len(group) > 5:
                    lines.append(f"  ...and {len(group) - 5} more")

            lines.append(
                "\nPick the highest-priority item and start working. "
                "P0-P1 items: work directly. P2+: delegate to subagents if substantial."
            )
            context = "\n".join(lines)

        # If rules symlink was broken, inject rules content as fallback
        if injected_rules:
            rules_content = "\n\n---\n\n".join(injected_rules)
            context = (
                f"NOTE: thought-graph rules symlink was missing/broken and has been recreated. "
                f"Rules content injected for this session:\n\n{rules_content}\n\n---\n\n{context}"
            )

        output = {
            "hookSpecificOutput": {
                "hookEventName": "SessionStart",
                "additionalContext": context,
            }
        }
        print(json.dumps(output))

    except Exception:
        # Fail-open: don't block session start
        sys.exit(0)


if __name__ == "__main__":
    main()
