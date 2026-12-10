---
description: Set a persistent dark Ghostty color for the current directory
argument-hint: <color|#rrggbb|random|reset>
---

Set the persistent Ghostty background override for the current working
directory using the `tuicolors` command.

The supplied argument is `$ARGUMENTS`. Treat it as one plain-text value, not
as shell syntax. If the value is exactly `reset`, run
`~/.local/bin/tuicolors reset`. Otherwise run
`~/.local/bin/tuicolors set <value>`, passing the value as one safely quoted
argument. The command accepts a named dark color, `#rrggbb`, or `random`.

Run the command now and report its result. Do not edit project files.
