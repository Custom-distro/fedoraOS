"""Load and validate per-app recipes (compat/apps/<id>.yaml)."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import paths
from .events import APP_NOT_FOUND, INVALID_RECIPE, CompatError

SUPPORT_VALUES = {"works", "partial", "unsupported"}
RUNNER_VALUES = {"wine", "proton"}
ARCH_VALUES = {"win64", "win32"}
DOWNLOAD_TYPES = {"zip", "exe", "msi"}
ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]*$")


@dataclass(frozen=True)
class Download:
    url: str
    type: str
    sha256: str | None = None


@dataclass(frozen=True)
class Recipe:
    id: str
    name: str
    support: str
    runner: str = "wine"
    runner_version: str = "default"
    prefix_arch: str = "win64"
    reason: str = ""
    winetricks: list[str] = field(default_factory=list)
    download: Download | None = None
    executable: str | None = None
    env: dict[str, str] = field(default_factory=dict)
    notes: str = ""
    source: str = ""  # file the recipe was loaded from (not part of the YAML)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data.pop("source")
        return data


def _require(data: dict[str, Any], key: str, where: str) -> Any:
    if key not in data or data[key] in (None, ""):
        raise CompatError(INVALID_RECIPE, f"{where}: missing required field '{key}'")
    return data[key]


def _one_of(value: str, allowed: set[str], key: str, where: str) -> str:
    if value not in allowed:
        raise CompatError(
            INVALID_RECIPE, f"{where}: '{key}' must be one of {sorted(allowed)}, got '{value}'"
        )
    return value


def parse_recipe(data: Any, where: str = "<recipe>") -> Recipe:
    """Turn raw YAML data into a validated Recipe, or raise CompatError(INVALID_RECIPE)."""
    if not isinstance(data, dict):
        raise CompatError(INVALID_RECIPE, f"{where}: recipe must be a mapping")

    app_id = str(_require(data, "id", where))
    if not ID_PATTERN.match(app_id):
        raise CompatError(
            INVALID_RECIPE, f"{where}: id '{app_id}' must be lowercase letters, digits and '-'"
        )

    support = _one_of(str(_require(data, "support", where)), SUPPORT_VALUES, "support", where)
    reason = str(data.get("reason") or "")
    if support != "works" and not reason:
        raise CompatError(INVALID_RECIPE, f"{where}: 'reason' is required when support is '{support}'")

    download = None
    raw_dl = data.get("download")
    if raw_dl is not None:
        if not isinstance(raw_dl, dict):
            raise CompatError(INVALID_RECIPE, f"{where}: 'download' must be a mapping")
        download = Download(
            url=str(_require(raw_dl, "url", f"{where} download")),
            type=_one_of(str(_require(raw_dl, "type", f"{where} download")), DOWNLOAD_TYPES,
                         "download.type", where),
            sha256=raw_dl.get("sha256"),
        )

    # Installable apps need something to download and something to run.
    if support != "unsupported":
        if download is None:
            raise CompatError(INVALID_RECIPE, f"{where}: 'download' is required for installable apps")
        _require(data, "executable", where)

    winetricks = data.get("winetricks") or []
    if not isinstance(winetricks, list) or not all(isinstance(v, str) for v in winetricks):
        raise CompatError(INVALID_RECIPE, f"{where}: 'winetricks' must be a list of strings")

    env = data.get("env") or {}
    if not isinstance(env, dict):
        raise CompatError(INVALID_RECIPE, f"{where}: 'env' must be a mapping")

    return Recipe(
        id=app_id,
        name=str(_require(data, "name", where)),
        support=support,
        runner=_one_of(str(data.get("runner", "wine")), RUNNER_VALUES, "runner", where),
        runner_version=str(data.get("runner_version", "default")),
        prefix_arch=_one_of(str(data.get("prefix_arch", "win64")), ARCH_VALUES, "prefix_arch", where),
        reason=reason,
        winetricks=list(winetricks),
        download=download,
        executable=data.get("executable"),
        env={str(k): str(v) for k, v in env.items()},
        notes=str(data.get("notes") or ""),
        source=where,
    )


def load_recipe_file(path: Path) -> Recipe:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise CompatError(INVALID_RECIPE, f"{path}: invalid YAML: {exc}") from exc
    recipe = parse_recipe(data, str(path))
    if recipe.id != path.stem:
        raise CompatError(INVALID_RECIPE, f"{path}: id '{recipe.id}' must match the file name")
    return recipe


def load_all(dirs: list[Path] | None = None) -> dict[str, Recipe]:
    """All recipes by id. Earlier folders win when the same id appears twice."""
    recipes: dict[str, Recipe] = {}
    for folder in dirs if dirs is not None else paths.apps_dirs():
        if not folder.is_dir():
            continue
        for path in sorted(folder.glob("*.yaml")):
            recipe = load_recipe_file(path)
            recipes.setdefault(recipe.id, recipe)
    return recipes


def get(app_id: str, dirs: list[Path] | None = None) -> Recipe:
    recipes = load_all(dirs)
    if app_id not in recipes:
        raise CompatError(APP_NOT_FOUND, f"No app with id '{app_id}'")
    return recipes[app_id]
