![hubLOCKS](capa-hublocks-animado.gif)

# hubLOCKS

[Português](README.pt-BR.md)

Safety locks for Claude Code. Free, Python only, runs on your computer.

## Locks

| Lock | What it does |
|---|---|
| Keys | Refuses to write or commit a password or key in the formats it knows |
| Publishing | Blocks `git push` until you release it; asks before other publishing |
| E-mail | Asks before an e-mail or message is sent by a tool or command |
| Freezing | Stops scripts that could freeze the computer at start-up |
| Folder | Warns when two conversations work in the same folder |
| Co-author (optional) | Requires the Claude co-author line on commits and PR merges |

## Install

```
git clone https://github.com/gazzire/hubLOCKS C:\hubLOCKS
```

```
python C:\hubLOCKS\tools\install_hooks.py
```

Add `--coauthor` for the optional lock. Use `--remove` to turn them off. The locks are copied to `~/.claude/hublocks-hooks`, so run the installer again after an update.

If you already use the locks from [HUBPro](https://github.com/gazzire/HUBPro), remove those first (`python tools/install_hooks.py --remove` in HUBPro), or every check runs twice.

## How it works

Claude Code runs each lock **before** Claude uses a tool. The lock reads what is about to happen and answers:

- nothing: the action goes on;
- **ask:** a window asks you to allow or refuse;
- **deny:** the action is blocked and Claude is told why.

## Each lock and how to unlock it

### Keys

Checks what is being written or run, what goes into a `git commit` and what a `git push` would send. Knows private keys and the AWS, GitHub, Anthropic, OpenAI, Google, Slack and Stripe live formats. Values marked as example or fake pass. **Denies.**

**To unlock:** there is no release. Take the key out of the text.

### Publishing

**Denies** `git push`. **Asks** before `gh pr create` or `merge`, `gh release`, `gh repo`, `gh gist create`, writing with `gh api`, `npm publish`, `twine upload` and `wrangler deploy`.

**To unlock `git push`**, for 15 minutes, run this yourself in PowerShell:

```
Set-Content "$HOME\.claude\hublocks-hooks\liberar-envio" ok
```

For the other commands, click allow in the window.

### E-mail

**Asks** before a mail or message tool, or a command that sends mail. Drafts and messages between Claude sessions pass.

**To unlock:** click allow in the window.

### Freezing

Checks `.ps1`, `.bat`, `.cmd` and `.py` files as Claude writes them. **Denies** a script that restarts itself with no lock, or that looks up the `Administrators` group by name. **Asks** about a loop with no pause and no way out.

**To unlock:** fix the script (for example, pass `-Elevated` and do not restart when it is there). When it asks, click allow.

### Folder

**Asks** before a command that changes branch or files (`switch`, `checkout`, `reset`, `stash`, `rebase`, `merge`, `pull`, `restore`, `clean`) in a folder where another conversation wrote in the last 30 minutes.

**To unlock:** click allow, wait 30 minutes, or use a separate copy with `git worktree add`.

### Co-author (optional)

**Denies** a commit or PR merge without this line, after a blank line: `Co-authored-by: Claude <noreply@anthropic.com>`

**To unlock**, for 15 minutes, run this yourself in PowerShell:

```
Set-Content "$HOME\.claude\hublocks-hooks\liberar-sem-coautoria" ok
```

## Release rules

Only you can release: Claude is refused when it tries to write a release file. The 15 minutes count from the last time you wrote it.

To turn **all** locks off, run this yourself:

```
python C:\hubLOCKS\tools\install_hooks.py --remove
```

## Limits

They catch known cases only. An "ask" may pass without a window in automatic mode, and no lock sees a click in a browser.

## Test

```
python -m unittest discover -s tests
```
