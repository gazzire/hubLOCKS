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

## Release

Only you can release, from your own terminal. Publishing, for 15 minutes:

```
Set-Content "$HOME\.claude\hublocks-hooks\liberar-envio" ok
```

Commit without the co-author line, for 15 minutes:

```
Set-Content "$HOME\.claude\hublocks-hooks\liberar-sem-coautoria" ok
```

## Limits

They catch known cases only. An "ask" may pass without a window in automatic mode, and no lock sees a click in a browser.

## Test

```
python -m unittest discover -s tests
```
