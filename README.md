# tuicolors-ghostty-mac

Set a dark Ghostty background from the current terminal title, with an
optional persistent color override for the current directory.

## Requirements

- macOS and Ghostty 1.4 or later
- `osascript`, `ps`, Python 3, and the macOS `install` utility

The color CLI is agent-independent. Hook configuration is agent-specific; the
included hook installer currently targets Codex.

The helper walks up its caller's process chain to the nearest terminal TTY. It
asks Ghostty for the title belonging to that exact TTY, then writes OSC 11 to
the same device. If it cannot identify exactly one matching Ghostty terminal,
it exits without changing a background.

Without an override, the first A–Z letter in the terminal title selects one of
the fixed dark shades in `bin/tuicolors`. The transient `Action Required |`
prefix is skipped when Codex adds it to the title.

## Directory color override

Set an override from a Ghostty terminal or an agent shell:

```sh
~/.local/bin/tuicolors set blue
~/.local/bin/tuicolors set '#203050'
~/.local/bin/tuicolors set random
~/.local/bin/tuicolors reset
```

Named colors use the fixed dark palette. Hex colors are saved exactly as
entered. `random` generates and saves a dark color. The override is stored in
`~/.config/tuicolors-ghostty-mac/directory-colors.json`, keyed by the
canonical current directory. The hook applies it to every open Ghostty
terminal whose working directory matches, so tabs with different titles share
the same color. `reset` removes the override and restores title-derived colors.

Agent hooks do not generally register slash commands. For example, Codex CLI
removed custom prompts in 0.117.0, so `/color` and `/prompts:color` are
unavailable there.

## Agent setup

```sh
./install.sh
```

`./install.sh` installs the CLI and Codex hooks; review and trust them in
`/hooks`. For another local agent, install the CLI and configure native hooks
to run `~/.local/bin/tuicolors apply --cwd <working-directory>`.

Use a session-start hook to initialize color and a before-prompt/before-agent
hook to refresh it. Prefer a title/rename event if available; none is listed in
the hook APIs below, so refresh may wait until the next prompt. Hooks must run
locally in Ghostty with access to the working directory and target TTY; remote
agents cannot change this Mac's terminal.

| Agent | Start / refresh events | User hook config | Global instructions |
| --- | --- | --- | --- |
| [Codex](https://developers.openai.com/codex/hooks) | `SessionStart` / `UserPromptSubmit` | `$CODEX_HOME/hooks.json` | `$CODEX_HOME/AGENTS.md` |
| [Claude Code](https://code.claude.com/docs/en/hooks) | `SessionStart` / `UserPromptSubmit` | `~/.claude/settings.json` | `~/.claude/CLAUDE.md` |
| [Cursor](https://cursor.com/docs/hooks) | `sessionStart` / `beforeSubmitPrompt` | `~/.cursor/hooks.json` | Settings → Rules → User |
| [Gemini CLI](https://geminicli.com/docs/hooks/reference/) | `SessionStart` / `BeforeAgent` | `~/.gemini/settings.json` | `~/.gemini/GEMINI.md` |

Add this compact rule to the agent's global instructions/rules so it can
change colors from any project:

> When Jeremy asks to change this directory's Ghostty color, run
> `~/.local/bin/tuicolors set <color>` from that directory (`<color>` may be a
> dark name, `#rrggbb`, or `random`). Run `~/.local/bin/tuicolors reset` to
> clear the override.

## Manual use

Run this from a Ghostty terminal:

```sh
~/.local/bin/set-bg-color-like-title
```

OSC 11 changes the terminal surface background, not the macOS window frame.
