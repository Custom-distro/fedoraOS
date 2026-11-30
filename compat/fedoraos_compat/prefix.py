"""One Wine prefix per app under ~/.local/share/fedoraos/prefixes/<app-id>/.

Week 2 scope: folders and install markers only. Week 3 adds `wineboot` + winetricks
through runner.py.
"""

from __future__ import annotations

import json
import shutil
from datetime import UTC, datetime
from pathlib import Path

from . import paths

MARKER = ".fedoraos-installed.json"


def prefix_path(app_id: str, root: Path | None = None) -> Path:
    return (root or paths.prefixes_dir()) / app_id


def exists(app_id: str, root: Path | None = None) -> bool:
    return prefix_path(app_id, root).is_dir()


def is_installed(app_id: str, root: Path | None = None) -> bool:
    return (prefix_path(app_id, root) / MARKER).is_file()


def status(app_id: str, root: Path | None = None) -> str:
    """installed | not_installed | broken (prefix exists but install never finished)."""
    if is_installed(app_id, root):
        return "installed"
    if exists(app_id, root):
        return "broken"
    return "not_installed"


def create(app_id: str, root: Path | None = None) -> Path:
    path = prefix_path(app_id, root)
    path.mkdir(parents=True, exist_ok=True)
    return path


def mark_installed(app_id: str, info: dict | None = None, root: Path | None = None) -> None:
    data = {"app_id": app_id, "installed_at": datetime.now(UTC).isoformat(), **(info or {})}
    (prefix_path(app_id, root) / MARKER).write_text(json.dumps(data, indent=2), encoding="utf-8")


def delete(app_id: str, root: Path | None = None) -> bool:
    """Remove the whole prefix. Returns False if there was nothing to remove."""
    path = prefix_path(app_id, root)
    base = (root or paths.prefixes_dir()).resolve()
    # Safety: never delete anything outside the prefixes folder.
    if path.resolve().parent != base:
        raise ValueError(f"Refusing to delete unexpected path: {path}")
    if not path.exists():
        return False
    shutil.rmtree(path)
    return True
