import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

HOOKS = pathlib.Path(__file__).resolve().parent.parent / "hooks"


class PublishGuardTest(unittest.TestCase):
    def setUp(self):
        # A copy, so a release file on this computer does not change the result.
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = pathlib.Path(folder.name)
        for name in ("common.py", "publish_guard.py"):
            shutil.copy(HOOKS / name, self.folder / name)

    def check(self, command):
        event = {"tool_name": "Bash", "tool_input": {"command": command}}
        done = subprocess.run([sys.executable, str(self.folder / "publish_guard.py")],
                              input=json.dumps(event).encode(), capture_output=True, check=True, timeout=30)
        if not done.stdout.strip():
            return None
        return json.loads(done.stdout)["hookSpecificOutput"]["permissionDecision"]

    def test_blocks_push(self):
        for command in ("git push", 'git -C "C:/a b" push -u origin x', "cd x && git push --dry-run"):
            self.assertEqual(self.check(command), "deny", command)

    def test_release_file_lets_push_through(self):
        (self.folder / "liberar-envio").write_text("ok")
        self.assertIsNone(self.check("git push"))

    def test_claude_cannot_release_by_itself(self):
        self.assertEqual(self.check("echo ok > ~/.claude/hublocks-hooks/liberar-envio"), "deny")

    def test_file_tools_cannot_release_either(self):
        event = {"tool_name": "Write", "tool_input": {"file_path": str(self.folder / "liberar-envio")}}
        done = subprocess.run([sys.executable, str(self.folder / "publish_guard.py")],
                              input=json.dumps(event).encode(), capture_output=True, check=True, timeout=30)
        self.assertIn('"deny"', done.stdout.decode())

    def test_asks_before_other_publishing(self):
        for command in ("gh pr create --fill", "gh pr merge 3 --merge", "npm publish", "wrangler pages deploy ."):
            self.assertEqual(self.check(command), "ask", command)

    def test_leaves_local_work_alone(self):
        for command in ("git status", "git commit -m 'push later'", "gh pr view 3", "npm test"):
            self.assertIsNone(self.check(command), command)


if __name__ == "__main__":
    unittest.main()
