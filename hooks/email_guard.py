"""PreToolUse hook: ask the person before an e-mail leaves.

It sees mail tools and mail commands. It cannot see a click on a "Send"
button in a browser.
"""
import re

from common import answer, read_event

# Messages between Claude sessions are not e-mail.
NOT_MAIL = re.compile(r"^mcp__(?:ccd_|claude)", re.I)
MAIL_TOOL = re.compile(r"^mcp__.+__(?:send_message|send_email|send_mail|send_draft|reply|reply_all|forward)$", re.I)
MAIL_COMMAND = re.compile(r"\bSend-MailMessage\b|\bsmtplib\b|\bsendmail\b|messages/send\b|\.Send\(\)", re.I)


def sends_mail(tool, data):
    if tool in ("Bash", "PowerShell"):
        return bool(MAIL_COMMAND.search(str(data.get("command", ""))))
    return not NOT_MAIL.search(tool) and bool(MAIL_TOOL.search(tool))


def main():
    event = read_event()
    if sends_mail(str(event.get("tool_name", "")), event.get("tool_input") or {}):
        answer("ask", "hubLOCKS: this sends an e-mail or message. Allow it? "
                      "(Isto envia um e-mail ou mensagem. Pode?)")


if __name__ == "__main__":
    main()
