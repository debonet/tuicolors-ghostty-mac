#!/bin/sh
set -eu

project_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
bin_dir="$HOME/.local/bin"
codex_home=${CODEX_HOME:-"$HOME/.codex"}
hooks_file="$codex_home/hooks.json"
hook_command="$bin_dir/codex-ghostty-title-color-hook"
prompt_dir="$codex_home/prompts"
prompt_file="$prompt_dir/color.md"

install -d -m 755 "$bin_dir" "$codex_home" "$prompt_dir"
install -m 755 "$project_dir/bin/tuicolors" "$bin_dir/tuicolors"
install -m 755 "$project_dir/bin/set-bg-color-like-title" "$bin_dir/set-bg-color-like-title"
install -m 755 "$project_dir/bin/codex-ghostty-title-color-hook" "$hook_command"
if [ -e "$prompt_file" ] && ! cmp -s "$project_dir/prompts/color.md" "$prompt_file"; then
  printf 'Refusing to overwrite existing prompt: %s\n' "$prompt_file" >&2
  exit 1
fi
install -m 644 "$project_dir/prompts/color.md" "$prompt_file"

python3 - "$hooks_file" "$hook_command" <<'PY'
import json
import os
import sys
from pathlib import Path

hooks_file = Path(sys.argv[1])
command = sys.argv[2]

if hooks_file.exists():
    config = json.loads(hooks_file.read_text())
else:
    config = {}

if not isinstance(config, dict):
    raise SystemExit(f"{hooks_file} must contain a JSON object")
hooks = config.setdefault("hooks", {})
if not isinstance(hooks, dict):
    raise SystemExit(f"{hooks_file}: 'hooks' must be a JSON object")

for event in ("SessionStart", "UserPromptSubmit"):
    groups = hooks.setdefault(event, [])
    if not isinstance(groups, list):
        raise SystemExit(f"{hooks_file}: hooks.{event} must be an array")

    group = next(
        (item for item in groups if isinstance(item, dict) and not item.get("matcher") and isinstance(item.get("hooks"), list)),
        None,
    )
    if group is None:
        group = {"hooks": []}
        groups.append(group)

    if not any(
        isinstance(item, dict)
        and item.get("type") == "command"
        and item.get("command") == command
        for item in group["hooks"]
    ):
        group["hooks"].append(
            {
                "type": "command",
                "command": command,
                "timeout": 5,
                "statusMessage": "Matching Ghostty background to the current title",
            }
        )

temporary = hooks_file.with_name(f"{hooks_file.name}.tmp.{os.getpid()}")
temporary.write_text(json.dumps(config, indent=2) + "\n")
os.replace(temporary, hooks_file)
PY

printf 'Installed tuicolors and Codex hooks.\n'
printf 'Open /hooks in Codex to review and trust the hook. Restart Codex to load /prompts:color.\n'
