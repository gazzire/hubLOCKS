import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import install_hooks  # noqa: E402
from install_hooks import update  # noqa: E402

OTHER = {"matcher": "Bash", "hooks": [{"type": "command", "command": "echo mine"}]}


class InstallTest(unittest.TestCase):
    def test_install_twice_then_remove_keeps_what_was_there(self):
        settings = {"theme": "auto", "hooks": {"PreToolUse": [OTHER]}}
        update(update(settings))
        self.assertEqual(len(settings["hooks"]["PreToolUse"]), 6)
        update(settings, remove=True)
        self.assertEqual(settings, {"theme": "auto", "hooks": {"PreToolUse": [OTHER]}})

    def test_coauthor_hook_only_when_asked_and_then_kept(self):
        settings = update({})
        self.assertNotIn("coauthor_guard", json.dumps(settings))
        update(update(settings, coauthor=True))
        self.assertEqual(json.dumps(settings).count("coauthor_guard"), 1)
        update(settings, remove=True)
        self.assertEqual(settings, {})

    def test_leaves_the_same_script_from_another_folder(self):
        theirs = {"matcher": "Bash", "hooks": [
            {"type": "command", "command": '"python" "/home/x/other-hooks/secret_guard.py"'}]}
        settings = update({"hooks": {"PreToolUse": [theirs]}})
        update(settings, remove=True)
        self.assertEqual(settings, {"hooks": {"PreToolUse": [theirs]}})

    def test_remove_on_empty_settings_adds_nothing(self):
        self.assertEqual(update({}, remove=True), {})

    def test_installed_commands_point_at_a_copy(self):
        with tempfile.TemporaryDirectory() as folder:
            settings = pathlib.Path(folder, "settings.json")
            subprocess.run([sys.executable, install_hooks.__file__, "--settings", str(settings)],
                           check=True, capture_output=True)
            entries = json.loads(settings.read_text())["hooks"]["PreToolUse"]
            for entry in entries:
                script = entry["hooks"][0]["command"].split('"')[3]
                self.assertIn("hublocks-hooks", script)
                self.assertTrue(pathlib.Path(script).is_file())


if __name__ == "__main__":
    unittest.main()
