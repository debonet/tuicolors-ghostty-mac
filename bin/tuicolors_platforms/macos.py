"""Fallback macOS adapter used when TERM_PROGRAM is unavailable."""

name = "macOS terminal"


def _not_implemented():
    raise RuntimeError(
        "TERM_PROGRAM is unset, so tuicolors cannot select a macOS terminal adapter. "
        "Set TERM_PROGRAM or add a macos_<terminal>.py adapter."
    )


def get_terminal_records():
    _not_implemented()


def nearest_tty():
    _not_implemented()


def write_color(terminal, color):
    _not_implemented()
