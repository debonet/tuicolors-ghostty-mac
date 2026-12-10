# tuicolors-ghostty-mac

Set a dark Ghostty background from the first letter of the current terminal
title, and keep it in sync with Codex chat titles.

## Requirements

- macOS and Ghostty 1.4 or later
- Codex CLI with lifecycle hooks enabled
- `osascript`, `ps`, Python 3, and the macOS `install` utility

The helper walks up its caller's process chain to the nearest terminal TTY. It
asks Ghostty for the title belonging to that exact TTY, then writes OSC 11 to
the same device. If it cannot identify exactly one matching Ghostty terminal,
it exits without changing a background.

The first A–Z letter in the terminal title selects one of the fixed dark
shades in `bin/set-bg-color-like-title`. The transient `Action Required |`
prefix is skipped when Codex adds it to the title.

## Install

```sh
./install.sh
```

The installer copies both commands to `~/.local/bin` and merges `SessionStart`
and `UserPromptSubmit` registrations into `${CODEX_HOME:-$HOME/.codex}/hooks.json`.
It preserves unrelated hooks and is safe to run more than once. Then open
`/hooks` in Codex, review and trust the Ghostty hook, and start a new session.

`SessionStart` sets the initial color. `UserPromptSubmit` checks it on each
submitted prompt, so a `/rename` is reflected when Codex submits a prompt after
the rename. Codex has no documented rename-specific hook event, so the change
may not be immediate when `/rename` itself is entered.

## Manual use

Run this from a Ghostty terminal:

```sh
~/.local/bin/set-bg-color-like-title
```

OSC 11 changes the terminal surface background, not the macOS window frame.
