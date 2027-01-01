import json
import pathlib
import subprocess
import sys

HOOKS = pathlib.Path(__file__).resolve().parent.parent / "hooks"


def run_hook(script, event):
    """Run a hook as Claude Code does; return its decision, or None."""
    done = subprocess.run([sys.executable, str(HOOKS / script)], input=json.dumps(event).encode(),
                          capture_output=True, check=True, timeout=30)
    if not done.stdout.strip():
        return None
    return json.loads(done.stdout)["hookSpecificOutput"]["permissionDecision"]
