"""Ghostty terminal discovery through its macOS AppleScript interface."""

import os
import re
import subprocess


name = "Ghostty"
_TTY_NAME = re.compile(r"^ttys[0-9]+$")


def get_terminal_records():
    script = "\n".join(
        [
            'tell application "Ghostty"',
            'set outputText to ""',
            'repeat with terminalItem in every terminal',
            'set outputText to outputText & (tty of terminalItem) & (ASCII character 9) & (working directory of terminalItem) & (ASCII character 9) & (name of terminalItem) & linefeed',
            'end repeat',
            'return outputText',
            'end tell',
        ]
    )
    result = subprocess.run(["osascript", "-e", script], text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Ghostty AppleScript query failed")

    terminals = []
    for line in result.stdout.splitlines():
        fields = line.split("\t", 2)
        if len(fields) != 3:
            continue
        tty, directory, title = fields
        if tty.startswith("/dev/") and directory:
            terminals.append(
                {
                    "tty": tty,
                    "directory": os.path.realpath(os.path.expanduser(directory)),
                    "title": title,
                }
            )
    return terminals


def nearest_tty():
    pid = os.getppid()
    for _ in range(32):
        if pid <= 1:
            break
        result = subprocess.run(["ps", "-p", str(pid), "-o", "tty="], text=True, capture_output=True)
        tty = result.stdout.strip()
        if _TTY_NAME.fullmatch(tty):
            return f"/dev/{tty}"
        result = subprocess.run(["ps", "-p", str(pid), "-o", "ppid="], text=True, capture_output=True)
        try:
            pid = int(result.stdout.strip())
        except ValueError:
            break
    raise RuntimeError("could not identify a Ghostty TTY in the caller's process ancestry")


def write_color(terminal, color):
    tty = terminal["tty"]
    if not re.fullmatch(r"/dev/ttys[0-9]+", tty):
        raise RuntimeError(f"refusing to write to an unexpected macOS terminal device: {tty}")
    with open(tty, "w") as terminal:
        terminal.write(f"\033]11;{color}\033\\")
