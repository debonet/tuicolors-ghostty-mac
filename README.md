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

Without an override, the first A–Z letter in the terminal title selects one of
the fixed dark shades in `bin/tuicolors`. The transient `Action Required |`
prefix is skipped when Codex adds it to the title.

## Directory color override

Restart Codex after installation, then use the custom prompt command:

```text
/prompts:color blue
/prompts:color #203050
/prompts:color random
/prompts:color reset
```

Named colors use the fixed dark palette. Hex colors are saved exactly as
entered. `random` generates and saves a dark color. The override is stored in
`~/.config/tuicolors-ghostty-mac/directory-colors.json`, keyed by the
canonical current directory. The hook applies it to every open Ghostty
terminal whose working directory matches, so tabs with different titles share
the same color. `reset` removes the override and restores title-derived colors.

Codex parses `/color` as an unknown built-in command before lifecycle hooks
run. This installer therefore registers `/prompts:color` using Codex's custom
prompt mechanism. It appears in the slash menu and passes its trailing
argument to the prompt. Codex currently marks custom prompts as deprecated;
skills are the supported successor, but use a different invocation.

## Install

```sh
./install.sh
```

The installer copies the commands to `~/.local/bin`, installs
`${CODEX_HOME:-$HOME/.codex}/prompts/color.md`, and merges `SessionStart` and
`UserPromptSubmit` registrations into `hooks.json`.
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
