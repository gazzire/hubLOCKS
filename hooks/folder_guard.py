"""PreToolUse hook: warn when two conversations work in the same folder.

It notes which conversation wrote in each git folder. A command that changes
the branch or the files under everyone asks first when another conversation
wrote there in the last half hour. Separate worktrees do not count.
"""
import hashlib
import json
import pathlib
import re
import time

from common import answer, read_event

STATE = pathlib.Path(__file__).resolve().parent / "folders"
RECENT = 30 * 60
MOVES = re.compile(r"\bgit\b(?:\s+-C\s+(?:\"[^\"]*\"|'[^']*'|\S+)|\s+-c\s+\S+)*\s+"
                   r"(?:switch|checkout|reset|stash(?!\s+(?:list|show))|rebase|merge(?!-)|pull|restore|clean)\b")
PLACE = re.compile(r"(?:\b(?:cd|Set-Location|pushd)\s+|\bgit\s+-C\s+)(\"[^\"]*\"|'[^']*'|[^\s;&|]+)")


def windows(path):
    """Git Bash writes C:\\x as /c/x."""
    return re.sub(r"^/([a-zA-Z])/", r"\1:/", path.strip("\"'"))


def repository(path):
    path = pathlib.Path(path)
    for folder in (path, *path.parents):
        if (folder / ".git").exists():
            return folder.resolve()
    return None


def target(event):
    """(git folder touched or None, whether the command moves it)."""
    data = event.get("tool_input") or {}
    cwd = pathlib.Path(event.get("cwd") or ".")
    if event.get("tool_name") in ("Write", "Edit", "NotebookEdit"):
        path = str(data.get("file_path") or data.get("notebook_path") or "")
        return (repository(cwd / path) if path else None), False
    command = str(data.get("command", ""))
    moves = MOVES.search(command)
    for found in PLACE.finditer(command[:moves.end()] if moves else command):
        cwd = cwd / windows(found.group(1))
    return repository(cwd), bool(moves)


def others(folder, session, now, state=STATE):
    """Note this conversation in the folder; return the others seen lately."""
    state.mkdir(parents=True, exist_ok=True)
    path = state / (hashlib.sha256(str(folder).lower().encode()).hexdigest()[:16] + ".json")
    try:
        seen = json.loads(path.read_text("utf-8"))
    except (OSError, ValueError):
        seen = {}
    seen = {k: v for k, v in seen.items() if now - v < RECENT}
    found = [k for k in seen if k != session]
    seen[session] = now
    path.write_text(json.dumps(seen), "utf-8")
    return found


def main():
    event = read_event()
    session = str(event.get("session_id", ""))
    folder, moves = target(event)
    writes = event.get("tool_name") in ("Write", "Edit", "NotebookEdit")
    if not session or folder is None or not (writes or moves or "commit" in str(event.get("tool_input"))):
        return
    if others(folder, session, time.time()) and moves:
        answer("ask", f"hubLOCKS: another conversation is working in {folder} (outra conversa está usando esta pasta). "
                      "This command changes the files under it. A separate copy avoids that: git worktree add.")


if __name__ == "__main__":
    main()
