"""PreToolUse hook: stop a script that could freeze the computer at start-up.

It reads the text of .ps1, .bat, .cmd and .py files and knows only the
patterns below. Starting the script and watching it is still needed.
"""
import pathlib
import re

from common import answer, read_event

# A word that shows the script remembers it already restarted itself.
LOCK = re.compile(r"ja_?elevad|elevated|noelevate|relaunch|reaberto|reabrir|tentativa|attempt|restarted", re.I)
SELF = {
    ".ps1": r"(?:Start-Process[^\n]*|&\s*)(?:\$PSCommandPath|\$MyInvocation\.MyCommand\.(?:Path|Definition))",
    ".bat": r"(?:\bstart\b|\bcall\b|Start-Process)[^\n]*%~?(?:f|dpnx)?0",
    ".py": r"\bos\.exec[lv]p?e?\(|ShellExecuteW\([^\n]*runas|Popen\([^\n]*(?:sys\.argv|__file__)",
}
ENDLESS = {
    ".ps1": (r"while\s*\(\s*\$true\s*\)|for\s*\(\s*;\s*;\s*\)", r"\b(?:break|return|exit|throw|Start-Sleep|Read-Host)\b"),
    ".py": (r"^\s*while\s+(?:True|1)\s*:", r"\b(?:break|return|raise|sleep|input|exit|accept|serve_forever)\b"),
}


def kind_of(path):
    suffix = pathlib.Path(path).suffix.lower()
    return ".bat" if suffix == ".cmd" else suffix


def problems(kind, text):
    """Return {name: (decision, what to do)} for one script."""
    found = {}
    if kind not in SELF:
        return found
    if re.search(SELF[kind], text, re.I):
        locked = LOCK.search(text) or (kind == ".bat" and re.search(r"%~?1", text))
        if not locked:
            found["restart"] = ("deny", "the script starts itself again with no lock. Pass a flag "
                                        "(for example -Elevated) and do not restart when it is there.")
    if re.search(r"IsInRole\(\s*[\"'](?:BUILTIN\\+)?Administrators[\"']", text, re.I):
        found["admin name"] = ("deny", "the group name 'Administrators' fails on Windows in other languages. "
                                       "Use [Security.Principal.WindowsBuiltInRole]::Administrator.")
    if kind == ".bat":
        for label in re.findall(r"^\s*:(\w+)", text, re.M):
            body = re.search(rf"^\s*:{label}\b(.*?)\bgoto\s+:?{label}\b", text, re.M | re.S | re.I)
            if body and not re.search(r"\b(?:if|exit|pause|timeout|choice|set /p)\b", body.group(1), re.I):
                found["loop"] = ("ask", "a goto loop has no pause and no way out.")
    elif kind in ENDLESS:
        loop, way_out = ENDLESS[kind]
        if re.search(loop, text, re.M | re.I) and not re.search(way_out, text, re.I):
            found["loop"] = ("ask", "a loop has no pause and no way out.")
    return found


def new_problems(event):
    """Only what this write or edit brings in."""
    data = event.get("tool_input") or {}
    path = str(data.get("file_path", ""))
    kind = kind_of(path)
    if event.get("tool_name") == "Write":
        return problems(kind, str(data.get("content", "")))
    old, new = str(data.get("old_string", "")), str(data.get("new_string", ""))
    try:
        before = pathlib.Path(path).read_text("utf-8-sig", "replace")
    except OSError:
        return problems(kind, new)
    count = -1 if data.get("replace_all") else 1
    had = problems(kind, before)
    return {k: v for k, v in problems(kind, before.replace(old, new, count)).items() if k not in had}


def main():
    found = new_problems(read_event())
    if not found:
        return
    decision = "deny" if any(d == "deny" for d, _ in found.values()) else "ask"
    answer(decision, "hubLOCKS, this could freeze the computer (pode travar o PC): "
                     + " ".join(text for _, text in found.values()))


if __name__ == "__main__":
    main()
