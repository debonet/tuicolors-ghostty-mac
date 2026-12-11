"""Load terminal adapters using the OS and TERM_PROGRAM environment variable."""

import importlib
import importlib.util
import os
import re
import sys


def for_current_platform():
    if sys.platform == "darwin":
        platform = "macos"
    elif sys.platform.startswith("linux"):
        platform = "linux"
    elif sys.platform == "win32":
        platform = "windows"
    else:
        raise RuntimeError(f"tuicolors does not support this operating system ({sys.platform})")

    terminal = os.environ.get("TERM_PROGRAM", "").strip()
    if terminal:
        slug = re.sub(r"[^a-z0-9]+", "_", terminal.lower()).strip("_")
        if not slug:
            raise RuntimeError(f"cannot make an adapter name from TERM_PROGRAM={terminal!r}")
        module_name = f"{__name__}.{platform}_{slug}"
        if importlib.util.find_spec(module_name) is None:
            if platform in {"linux", "windows"}:
                module_name = f"{__name__}.{platform}"
            else:
                raise RuntimeError(
                    f"no {platform} terminal adapter for TERM_PROGRAM={terminal!r}; "
                    f"add {module_name.rsplit('.', 1)[-1]}.py to tuicolors_platforms"
                )
    else:
        module_name = f"{__name__}.{platform}"

    return importlib.import_module(module_name)
