"""Where fedoraos-compat reads recipes and keeps per-user data.

Environment overrides (handy for development and tests):
  FEDORAOS_APPS_DIRS  colon-separated list of recipe folders (searched in order)
  FEDORAOS_DATA_HOME  per-user data root (default: $XDG_DATA_HOME/fedoraos)
  FEDORAOS_CACHE_HOME per-user cache root (default: $XDG_CACHE_HOME/fedoraos)
"""

from __future__ import annotations

import os
from pathlib import Path

# Recipes shipped in the OS image (read-only on Atomic systems).
SYSTEM_APPS_DIR = Path("/usr/share/fedoraos/apps")


def _xdg(var: str, default: str) -> Path:
    value = os.environ.get(var)
    return Path(value) if value else Path.home() / default


def apps_dirs() -> list[Path]:
    """Recipe folders, highest priority first."""
    override = os.environ.get("FEDORAOS_APPS_DIRS")
    if override:
        return [Path(p) for p in override.split(":") if p]
    user_dir = data_home() / "apps"  # lets a user add or override a recipe
    return [user_dir, SYSTEM_APPS_DIR]


def data_home() -> Path:
    override = os.environ.get("FEDORAOS_DATA_HOME")
    return Path(override) if override else _xdg("XDG_DATA_HOME", ".local/share") / "fedoraos"


def cache_home() -> Path:
    override = os.environ.get("FEDORAOS_CACHE_HOME")
    return Path(override) if override else _xdg("XDG_CACHE_HOME", ".cache") / "fedoraos"


def prefixes_dir() -> Path:
    return data_home() / "prefixes"


def logs_dir() -> Path:
    return cache_home() / "logs"


def downloads_dir() -> Path:
    return cache_home() / "downloads"
