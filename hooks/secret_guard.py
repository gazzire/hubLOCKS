"""PreToolUse hook: refuse to write or publish a password or key."""
import pathlib
import re
import subprocess

from common import answer, read_event

PATTERNS = {
    "private key": r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----",
    "AWS key": r"\bAKIA[0-9A-Z]{16}\b",
    "GitHub token": r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})",
    "Anthropic key": r"\bsk-ant-[A-Za-z0-9_-]{20,}",
    "OpenAI key": r"\bsk-(?:proj-)?[A-Za-z0-9]{32,}",
    "Google key": r"\bAIza[0-9A-Za-z_-]{35}",
    "Slack token": r"\bxox[abprs]-[0-9A-Za-z-]{10,}",
    "Stripe live key": r"\b[sr]k_live_[0-9A-Za-z]{20,}",
}
EXAMPLE = re.compile(r"example|exemplo|fake|dummy|x{6,}|0{8,}", re.I)


def find_secret(text):
    for name, pattern in PATTERNS.items():
        for match in re.finditer(pattern, text):
            if not EXAMPLE.search(match.group()):
                return name
    return None


def git(folder, *args):
    try:
        done = subprocess.run(["git", "-C", folder, *args], capture_output=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return done.stdout.decode("utf-8", "replace")


def added_lines(diff):
    return "\n".join(line[1:] for line in diff.splitlines() if line.startswith("+"))


def new_files(folder):
    """Files "git add" is about to take in; large ones are skipped."""
    for name in git(folder, "ls-files", "-z", "--others", "--exclude-standard").split("\0"):
        path = pathlib.Path(folder, name)
        if name and path.is_file() and path.stat().st_size < 1_000_000:
            yield path.read_text("utf-8", "replace")


def text_to_check(event):
    data = event.get("tool_input") or {}
    parts = [str(data.get(key, "")) for key in ("content", "new_string", "new_source", "command")]
    command = str(data.get("command", ""))
    folder = event.get("cwd") or "."
    if re.search(r"\bgit\b.*\bcommit\b", command):
        # "HEAD" also covers "git commit -a".
        parts.append(added_lines(git(folder, "diff", "HEAD")))
        parts.append(added_lines(git(folder, "diff", "--cached")))
        if re.search(r"\bgit\b.*\badd\b", command):
            parts.extend(new_files(folder))
    if re.search(r"\bgit\b.*\bpush\b", command):
        parts.append(added_lines(git(folder, "log", "-p", "HEAD", "--not", "--remotes")))
    return "\n".join(parts)


def main():
    name = find_secret(text_to_check(read_event()))
    if name:
        answer("deny", f"hubLOCKS: looks like a {name}. Keep it out of files and Git. "
                       f"(Parece uma chave: nao grave nem publique.)")


if __name__ == "__main__":
    main()
