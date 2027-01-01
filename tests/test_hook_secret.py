import pathlib
import subprocess
import tempfile
import unittest

try:
    from tests.hook_helpers import run_hook
except ImportError:
    from hook_helpers import run_hook

# Built at run time so this file holds no key.
KEY = "ghp_" + "aB3dE5fG7h" * 4


class SecretGuardTest(unittest.TestCase):
    def check(self, tool, data, cwd="."):
        return run_hook("secret_guard.py", {"tool_name": tool, "tool_input": data, "cwd": cwd})

    def test_blocks_key_in_file_edit_and_command(self):
        self.assertEqual(self.check("Write", {"content": f"token = '{KEY}'"}), "deny")
        self.assertEqual(self.check("Edit", {"new_string": KEY}), "deny")
        self.assertEqual(self.check("Bash", {"command": f"echo {KEY} > a.txt"}), "deny")

    def test_lets_normal_text_and_examples_pass(self):
        self.assertIsNone(self.check("Write", {"content": "password = input()"}))
        self.assertIsNone(self.check("Write", {"content": "AKIA" + "IOSFODNN7EXAMPLE"}))

    def test_blocks_commit_of_a_staged_key(self):
        with tempfile.TemporaryDirectory() as folder:
            subprocess.run(["git", "init", "-q", folder], check=True)
            pathlib.Path(folder, "a.py").write_text(f"T = '{KEY}'\n")
            subprocess.run(["git", "-C", folder, "add", "a.py"], check=True)
            self.assertEqual(self.check("Bash", {"command": "git commit -m x"}, folder), "deny")

    def test_blocks_add_and_commit_of_a_new_file(self):
        with tempfile.TemporaryDirectory() as folder:
            subprocess.run(["git", "init", "-q", folder], check=True)
            pathlib.Path(folder, "a.py").write_text(f"T = '{KEY}'\n")
            command = "git add a.py && git commit -m x"
            self.assertEqual(self.check("Bash", {"command": command}, folder), "deny")


if __name__ == "__main__":
    unittest.main()
