"""Turn the hubLOCKS hooks on or off in a Claude Code settings file.

    python tools/install_hooks.py            # ~/.claude/settings.json
    python tools/install_hooks.py --coauthor   # also require the Claude co-author line
    python tools/install_hooks.py --remove

The hooks are copied next to the settings file, so moving this folder or
changing its branch does not break them.
"""
import argparse
import json
import pathlib
import shutil
import sys

HOOKS = pathlib.Path(__file__).resolve().parent.parent / "hooks"
MATCHERS = {
    "secret_guard.py": "Write|Edit|NotebookEdit|Bash|PowerShell",
    "publish_guard.py": "Write|Edit|Bash|PowerShell",
    "email_guard.py": "Bash|PowerShell|mcp__.*",
    "freeze_guard.py": "Write|Edit",
    "folder_guard.py": "Write|Edit|NotebookEdit|Bash|PowerShell",
}
# Only with --coauthor; once on, a new install keeps it.
OPTIONAL = {"coauthor_guard.py": "Write|Edit|NotebookEdit|Bash|PowerShell"}


def ours(entry, names=(*MATCHERS, *OPTIONAL)):
    # Only the copies in our own folder: other tools may use the same file names.
    return any(f"hublocks-hooks/{name}" in hook.get("command", "").replace("\\", "/")
               for hook in entry.get("hooks", []) for name in names)


def copy_hooks(folder):
    folder.mkdir(parents=True, exist_ok=True)
    for source in HOOKS.glob("*.py"):
        shutil.copy(source, folder / source.name)


def update(settings, remove=False, folder=pathlib.Path("hublocks-hooks"), coauthor=False):
    """Replace our entries and keep every other one."""
    hooks = settings.setdefault("hooks", {})
    before = hooks.get("PreToolUse", [])
    entries = [e for e in before if not ours(e)]
    if not remove:
        python = pathlib.Path(sys.executable).as_posix()
        wanted = dict(MATCHERS)
        for name, matcher in OPTIONAL.items():
            if coauthor or any(ours(e, (name,)) for e in before):
                wanted[name] = matcher
        for name, matcher in wanted.items():
            command = f'"{python}" "{(folder / name).as_posix()}"'
            entries.append({"matcher": matcher,
                            "hooks": [{"type": "command", "command": command, "timeout": 60}]})
    if entries:
        hooks["PreToolUse"] = entries
    else:
        hooks.pop("PreToolUse", None)
    if not hooks:
        del settings["hooks"]
    return settings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--settings", type=pathlib.Path,
                        default=pathlib.Path.home() / ".claude" / "settings.json")
    parser.add_argument("--remove", action="store_true")
    parser.add_argument("--coauthor", action="store_true")
    args = parser.parse_args()
    settings = {}
    if args.settings.exists():
        settings = json.loads(args.settings.read_text(encoding="utf-8-sig"))
        shutil.copy(args.settings, str(args.settings) + ".bak")
    args.settings.parent.mkdir(parents=True, exist_ok=True)
    folder = args.settings.resolve().parent / "hublocks-hooks"
    if not args.remove:
        copy_hooks(folder)
    args.settings.write_text(json.dumps(update(settings, args.remove, folder, args.coauthor), indent=2) + "\n", encoding="utf-8")
    print(("Removed from " if args.remove else "Installed in ") + str(args.settings))


if __name__ == "__main__":
    main()
