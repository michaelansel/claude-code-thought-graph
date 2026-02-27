#!/usr/bin/env python3
"""thought-graph stop hook — commit graph changes and surface ready work.

Execution flow:
1. If not autonomous mode (CLAUDE_DOCKER_TRIGGER_HANDOFF not set) → auto-commit only, exit 0
2. Phoenix protocol check: if /tmp/thought-graph-phoenix exists → delete it, exit 0
3. Auto-commit graph changes
4. Safety valve: if no graph progress for 10 consecutive stops, let Claude stop
5. If P0 work exists → block with work list
6. Otherwise → exit 0
"""
import json
import os
import subprocess
import sys


PLUGIN_ROOT = os.environ.get("CLAUDE_PLUGIN_ROOT",
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INSTANCE_ROOT = os.getcwd()
TG = os.path.join(PLUGIN_ROOT, "tg")
EVENTS_FILE = os.path.join(INSTANCE_ROOT, "graph", "events.jsonl")
MAX_STUCK_BLOCKS = 10
HIGH_PRIORITY_THRESHOLD = 0  # Block only for P0

PHOENIX_FLAG = "/tmp/thought-graph-phoenix"


def count_events():
    """Count lines in events.jsonl as a proxy for graph activity."""
    try:
        with open(EVENTS_FILE) as f:
            return sum(1 for _ in f)
    except FileNotFoundError:
        return 0


def load_state(session_id):
    """Load per-session state from /tmp."""
    path = f"/tmp/thought-graph-stop-count-{session_id}"
    try:
        with open(path) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"block_count": 0, "last_event_count": 0}


def save_state(session_id, state):
    """Persist per-session state to /tmp."""
    path = f"/tmp/thought-graph-stop-count-{session_id}"
    with open(path, "w") as f:
        json.dump(state, f)


def auto_commit():
    """Commit any uncommitted graph changes."""
    try:
        subprocess.run(
            ["git", "add", "graph/"],
            cwd=INSTANCE_ROOT, capture_output=True, check=False
        )
        result = subprocess.run(
            ["git", "commit", "-m", "thought-graph: auto-sync graph"],
            cwd=INSTANCE_ROOT, capture_output=True, check=False
        )
        return result.returncode == 0
    except Exception:
        return False


def check_uncommitted_work():
    """Check for uncommitted work in the repo (staged, unstaged, untracked).

    Returns (has_work, description) where description is a human-readable
    summary of what's uncommitted. Returns (False, "") if clean.
    """
    try:
        result = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=INSTANCE_ROOT, capture_output=True, text=True, check=False
        )
        lines = [l for l in result.stdout.splitlines() if l.strip()]
        if not lines:
            return False, ""
        shown = lines[:10]
        extra = len(lines) - len(shown)
        summary = "\n".join(f"  {l}" for l in shown)
        if extra > 0:
            summary += f"\n  ...and {extra} more"
        return True, summary
    except Exception:
        return False, ""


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
    # Fail-open: parse stdin, if it fails let Claude stop
    try:
        raw = sys.stdin.read()
        data = json.loads(raw) if raw.strip() else {}
    except (json.JSONDecodeError, Exception):
        sys.exit(0)  # fail-open

    session_id = data.get("session_id", "unknown")

    # Interactive mode: auto-commit graph, then check for any remaining uncommitted work.
    # CLAUDE_DOCKER_TRIGGER_HANDOFF is set by claude-docker — its presence means autonomous mode.
    if not os.environ.get("CLAUDE_DOCKER_TRIGGER_HANDOFF"):
        try:
            auto_commit()
        except Exception:
            pass
        has_work, work_summary = check_uncommitted_work()
        if has_work:
            print(json.dumps({
                "decision": "block",
                "reason": (
                    "Uncommitted work detected. Decide what to do before stopping:\n\n"
                    f"{work_summary}\n\n"
                    "Options:\n"
                    "  • Commit with an appropriate message\n"
                    "  • Discard unneeded changes (git restore)\n"
                    "  • Add to .gitignore if intentionally untracked"
                ),
            }))
            return
        sys.exit(0)

    # Phoenix protocol: agent requested graceful stop + restart
    if os.path.exists(PHOENIX_FLAG):
        try:
            os.unlink(PHOENIX_FLAG)
        except OSError:
            pass
        sys.exit(0)

    # Always auto-commit graph changes
    try:
        auto_commit()
    except Exception:
        pass  # fail-open on commit errors

    # Check for uncommitted work outside graph/ and prompt Claude to handle it
    try:
        has_work, work_summary = check_uncommitted_work()
        if has_work:
            print(json.dumps({
                "decision": "block",
                "reason": (
                    "Uncommitted work detected. Decide what to do before stopping:\n\n"
                    f"{work_summary}\n\n"
                    "Options:\n"
                    "  • Commit with an appropriate message\n"
                    "  • Discard unneeded changes (git restore)\n"
                    "  • Add to .gitignore if intentionally untracked"
                ),
            }))
            return
    except Exception:
        pass  # fail-open

    # Load session state
    try:
        state = load_state(session_id)
        current_events = count_events()

        if current_events > state["last_event_count"]:
            state["block_count"] = 0
        else:
            state["block_count"] += 1

        state["last_event_count"] = current_events
        save_state(session_id, state)

        # Safety valve: if stuck too long, let Claude stop
        if state["block_count"] >= MAX_STUCK_BLOCKS:
            sys.exit(0)

    except Exception:
        sys.exit(0)

    # Check for high-priority ready work
    try:
        items = get_ready_items()
        high_priority = [i for i in items if i.get("priority", 99) <= HIGH_PRIORITY_THRESHOLD]

        if high_priority:
            shown = high_priority[:3]
            item_lines = "\n".join(
                f"  [{i['priority']}] {i['id']}: {i['title']}" for i in shown
            )
            remaining = len(high_priority) - len(shown)
            if remaining > 0:
                item_lines += f"\n  ...and {remaining} more"

            reason = (
                f"You have {len(high_priority)} high-priority ready items (P0). "
                f"Run tg ready, pick the highest priority, and work on it.\n\n"
                f"Top items:\n{item_lines}"
            )
            print(json.dumps({"decision": "block", "reason": reason}))
            return

    except Exception:
        sys.exit(0)  # fail-open

    sys.exit(0)


if __name__ == "__main__":
    main()
