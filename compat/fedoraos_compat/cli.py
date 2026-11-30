"""Command-line interface. Contract with the GUI lives in docs/api.md.

Exit codes: 0 success, 1 expected error (JSON error event printed), 2 usage error.
"""

from __future__ import annotations

import argparse
import sys
from typing import Any

from . import __version__, prefix, recipes
from .events import NOT_IMPLEMENTED, CompatError, error, print_json


def app_summary(recipe: recipes.Recipe) -> dict[str, Any]:
    data: dict[str, Any] = {
        "id": recipe.id,
        "name": recipe.name,
        "status": prefix.status(recipe.id),
        "support": recipe.support,
    }
    if recipe.reason:
        data["reason"] = recipe.reason
    return data


def cmd_list(args: argparse.Namespace) -> int:
    apps = [app_summary(r) for r in recipes.load_all().values()]
    apps.sort(key=lambda a: a["name"].lower())
    if args.json:
        print_json({"apps": apps})
    else:
        for a in apps:
            print(f"{a['id']:<20} {a['status']:<14} {a['support']:<12} {a['name']}")
    return 0


def cmd_info(args: argparse.Namespace) -> int:
    recipe = recipes.get(args.app)
    data = {**recipe.to_dict(), "status": prefix.status(recipe.id),
            "prefix": str(prefix.prefix_path(recipe.id))}
    if args.json:
        print_json(data)
    else:
        for key, value in data.items():
            print(f"{key}: {value}")
    return 0


def cmd_not_implemented(args: argparse.Namespace) -> int:
    raise CompatError(NOT_IMPLEMENTED, f"'{args.command}' is planned for a later week")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="fedoraos-compat",
                                     description="Install and run Windows apps on fedoraOS.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    def add(name: str, func, help_text: str, needs_app: bool) -> None:
        p = sub.add_parser(name, help=help_text)
        if needs_app:
            p.add_argument("app", help="app id, e.g. streamerbot")
        p.add_argument("--json", action="store_true", help="machine-readable output for the GUI")
        p.set_defaults(func=func)

    add("list", cmd_list, "list all apps and their status", needs_app=False)
    add("info", cmd_info, "show one app", needs_app=True)
    for name in ("install", "run", "uninstall", "repair"):
        add(name, cmd_not_implemented, f"{name} an app (coming soon)", needs_app=True)
    add("doctor", cmd_not_implemented, "check GPU, drivers and disk (coming soon)", needs_app=False)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except CompatError as exc:
        if getattr(args, "json", False):
            error(exc.code, exc.message)
        else:
            print(f"error [{exc.code}]: {exc.message}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
