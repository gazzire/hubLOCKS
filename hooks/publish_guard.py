"""PreToolUse hook: stop "git push" and ask before other publishing.

An "ask" may pass without a window in automatic mode, so "git push" is
refused. The person releases it for a short time by writing the file
"liberar-envio" next to this hook.
"""
import pathlib
import re
import time

from common import answer, read_event

RELEASE = pathlib.Path(__file__).resolve().parent / "liberar-envio"
MINUTES = 15
PUSH = r"\bgit(?:\.exe)?(?:\s+-[Cc]\s+(?:\"[^\"]*\"|'[^']*'|\S+))*\s+push\b"
OTHER = [
    r"\bgh\s+(?:pr\s+(?:create|merge)|release\s+(?:create|upload|delete)|repo\s+(?:create|edit|delete)|gist\s+create)\b",
    r"\bgh\s+api\b.*(?:\s-X\s*|--method[\s=]+)(?:POST|PUT|PATCH|DELETE)\b",
    r"\b(?:npm|pnpm|yarn)\s+publish\b",
    r"\btwine\s+upload\b",
    r"\bwrangler\s+(?:pages\s+)?(?:deploy|publish)\b",
]


def released():
    try:
        age = time.time() - RELEASE.stat().st_mtime
    except OSError:
        return False
    return 0 <= age + 5 and age < MINUTES * 60


def decide(command):
    """Return (decision, reason), or None to let the command run."""
    if RELEASE.name in command.lower():
        return "deny", "hubLOCKS: only the person may release publishing. (Só você libera o envio.)"
    if re.search(PUSH, command, re.I):
        if released():
            return None
        return "deny", ("hubLOCKS: publishing is blocked. The person releases it for "
                        f"{MINUTES} minutes by writing the file {RELEASE} in their own terminal. "
                        "(Envio barrado até a pessoa liberar.)")
    if any(re.search(pattern, command, re.I) for pattern in OTHER):
        return "ask", "hubLOCKS: this publishes something online. Allow it? (Isto publica na internet. Pode?)"
    return None


def main():
    data = read_event().get("tool_input") or {}
    # A file tool must not write the release file either.
    target = str(data.get("command") or data.get("file_path") or "")
    result = decide(target)
    if result:
        answer(*result)


if __name__ == "__main__":
    main()
