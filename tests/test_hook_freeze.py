import pathlib
import tempfile
import unittest

try:
    from tests.hook_helpers import run_hook
except ImportError:
    from hook_helpers import run_hook

ADMIN = "$p.IsInRole('Administrators')"
RESTART = 'Start-Process powershell -Verb RunAs -ArgumentList "-File `"$PSCommandPath`""'


class FreezeGuardTest(unittest.TestCase):
    def write(self, name, content):
        return run_hook("freeze_guard.py", {"tool_name": "Write",
                                            "tool_input": {"file_path": name, "content": content}})

    def test_blocks_the_case_that_froze_a_pc(self):
        self.assertEqual(self.write("a.ps1", f"if (-not {ADMIN}) {{ {RESTART} }}"), "deny")

    def test_blocks_restart_without_lock(self):
        self.assertEqual(self.write("a.ps1", RESTART), "deny")
        self.assertEqual(self.write("a.bat", 'start "" "%~f0"'), "deny")
        self.assertEqual(self.write("a.py", "os.execv(sys.executable, sys.argv)"), "deny")

    def test_accepts_restart_with_lock(self):
        self.assertIsNone(self.write("a.ps1", f"param([switch]$Elevated)\nif (-not $Elevated) {{ {RESTART} -Elevated }}"))
        self.assertIsNone(self.write("a.cmd", 'if "%~1"=="" start "" "%~f0" again'))

    def test_asks_about_a_loop_with_no_way_out(self):
        self.assertEqual(self.write("a.ps1", "while ($true) { Get-Date }"), "ask")
        self.assertEqual(self.write("a.py", "while True:\n    n = 1\n"), "ask")
        self.assertEqual(self.write("a.bat", ":again\necho x\ngoto again"), "ask")
        self.assertIsNone(self.write("a.py", "while True:\n    time.sleep(1)\n"))

    def test_ignores_other_files(self):
        self.assertIsNone(self.write("notes.md", RESTART))

    def test_edit_reports_only_what_it_brings_in(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder, "a.ps1")
            path.write_text("Write-Host 1\n")
            edit = {"file_path": str(path), "old_string": "Write-Host 1", "new_string": RESTART}
            event = {"tool_name": "Edit", "tool_input": edit}
            self.assertEqual(run_hook("freeze_guard.py", event), "deny")
            path.write_text(RESTART + "\nWrite-Host 1\n")
            edit["new_string"] = "Write-Host 2"
            self.assertIsNone(run_hook("freeze_guard.py", event))


if __name__ == "__main__":
    unittest.main()
