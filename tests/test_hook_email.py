import unittest

try:
    from tests.hook_helpers import run_hook
except ImportError:
    from hook_helpers import run_hook


class EmailGuardTest(unittest.TestCase):
    def check(self, tool, data=None):
        return run_hook("email_guard.py", {"tool_name": tool, "tool_input": data or {}})

    def test_asks_before_sending(self):
        for tool in ("mcp__abc-123__send_message", "mcp__abc-123__reply", "mcp__abc-123__forward"):
            self.assertEqual(self.check(tool), "ask", tool)
        self.assertEqual(self.check("PowerShell", {"command": "Send-MailMessage -To a@b.test"}), "ask")

    def test_leaves_drafts_and_session_messages_alone(self):
        for tool in ("mcp__abc-123__create_draft", "mcp__abc-123__search_threads",
                     "mcp__ccd_session_mgmt__send_message"):
            self.assertIsNone(self.check(tool), tool)


if __name__ == "__main__":
    unittest.main()
