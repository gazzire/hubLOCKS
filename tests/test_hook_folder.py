import pathlib
import shutil
import sys
import tempfile
import unittest

from hook_helpers import HOOKS, run_hook

sys.path.insert(0, str(HOOKS))
import folder_guard  # noqa: E402


class FolderGuardTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = pathlib.Path(temp.name).resolve()
        (self.root / "repo" / ".git").mkdir(parents=True)
        self.addCleanup(shutil.rmtree, folder_guard.STATE, True)

    def event(self, session, tool="Bash", **data):
        return {"session_id": session, "cwd": str(self.root), "tool_name": tool, "tool_input": data}

    def test_asks_only_when_another_conversation_wrote_there(self):
        switch = self.event("b", command="cd repo && git switch main")
        self.assertIsNone(run_hook("folder_guard.py", switch))
        self.assertIsNone(run_hook("folder_guard.py", self.event("a", "Edit", file_path="repo/x.py")))
        self.assertEqual(run_hook("folder_guard.py", switch), "ask")
        self.assertIsNone(run_hook("folder_guard.py", self.event("b", command="git -C repo status")))

    def test_old_notes_expire(self):
        state = self.root / "state"
        folder_guard.others(self.root, "a", 0, state)
        self.assertEqual(folder_guard.others(self.root, "b", folder_guard.RECENT + 1, state), [])

    def test_reads_the_folder_of_the_command(self):
        target = folder_guard.target(self.event("a", command='git -C "repo" reset --hard'))
        self.assertEqual(target, (self.root / "repo", True))
        self.assertFalse(folder_guard.target(self.event("a", command="cd repo; git stash list"))[1])


if __name__ == "__main__":
    unittest.main()
