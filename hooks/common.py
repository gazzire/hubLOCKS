"""Shared input and output for the hubLOCKS Claude Code hooks."""
import json
import sys


def read_event():
    try:
        event = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
    except (ValueError, UnicodeDecodeError):
        return {}
    return event if isinstance(event, dict) else {}


def answer(decision, reason):
    """Tell Claude Code to "deny" the call or to "ask" the person first."""
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": decision,
        "permissionDecisionReason": reason,
    }}))
