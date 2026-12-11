#!/bin/sh
set -eu

project_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
bin_dir="$HOME/.local/bin"
platform_dir="$bin_dir/tuicolors_platforms"
config_dir="${XDG_CONFIG_HOME:-"$HOME/.config"}/tuicolors"
codex_home=${CODEX_HOME:-"$HOME/.codex"}
hooks_file="$codex_home/hooks.json"
hook_command="$bin_dir/codex-tuicolors-hook"
legacy_hook_command="$bin_dir/codex-ghostty-title-color-hook"

install -d -m 755 "$bin_dir" "$platform_dir" "$codex_home" "$config_dir"
install -m 755 "$project_dir/bin/tuicolors" "$bin_dir/tuicolors"
install -m 755 "$project_dir/bin/set-bg-color-like-title" "$bin_dir/set-bg-color-like-title"
install -m 755 "$project_dir/bin/codex-tuicolors-hook" "$hook_command"
install -m 644 "$project_dir"/bin/tuicolors_platforms/*.py "$platform_dir/"

python3 - "$hooks_file" "$hook_command" "$legacy_hook_command" "$config_dir/config" <<'PY'
import json
import os
import sys
from pathlib import Path

hooks_file = Path(sys.argv[1])
command = sys.argv[2]
legacy_command = sys.argv[3]
settings_file = Path(sys.argv[4])

if not settings_file.exists():
    temporary = settings_file.with_name(f"{settings_file.name}.tmp.{os.getpid()}")
    temporary.write_text(
        json.dumps(
            {"perDirectory": True, "filename": ".tuicolor", "addToGitignore": True},
            indent=2,
        )
        + "\n"
    )
    os.replace(temporary, settings_file)

if hooks_file.exists():
    config = json.loads(hooks_file.read_text())
else:
    config = {}

if not isinstance(config, dict):
    raise SystemExit(f"{hooks_file} must contain a JSON object")
hooks = config.setdefault("hooks", {})
if not isinstance(hooks, dict):
    raise SystemExit(f"{hooks_file}: 'hooks' must be a JSON object")

for groups in hooks.values():
    if not isinstance(groups, list):
        continue
    for group in groups:
        if isinstance(group, dict) and isinstance(group.get("hooks"), list):
            group["hooks"] = [
                item
                for item in group["hooks"]
                if not isinstance(item, dict) or item.get("command") != legacy_command
            ]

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
                "statusMessage": "Matching terminal background to the current title",
            }
        )

temporary = hooks_file.with_name(f"{hooks_file.name}.tmp.{os.getpid()}")
temporary.write_text(json.dumps(config, indent=2) + "\n")
os.replace(temporary, hooks_file)
Path(legacy_command).unlink(missing_ok=True)
PY

printf 'Installed tuicolors and Codex hooks.\n'
printf 'Open /hooks in Codex to review and trust the hook.\n'
