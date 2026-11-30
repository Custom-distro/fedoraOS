"""JSON output and error codes shared by all commands (see docs/api.md)."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

# Error codes are part of the CLI <-> GUI contract. Add new ones here and in docs/api.md.
APP_NOT_FOUND = "APP_NOT_FOUND"
INVALID_RECIPE = "INVALID_RECIPE"
NOT_INSTALLED = "NOT_INSTALLED"
ALREADY_INSTALLED = "ALREADY_INSTALLED"
UNSUPPORTED_APP = "UNSUPPORTED_APP"
DOWNLOAD_FAILED = "DOWNLOAD_FAILED"
RUNNER_MISSING = "RUNNER_MISSING"
NOT_IMPLEMENTED = "NOT_IMPLEMENTED"


class CompatError(Exception):
    """An expected failure with a stable error code for the GUI."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def print_json(data: dict[str, Any], out: TextIO | None = None) -> None:
    """Print one JSON object on one line and flush, so the GUI can read it immediately."""
    out = out or sys.stdout  # looked up at call time, so tests can capture it
    out.write(json.dumps(data, ensure_ascii=False) + "\n")
    out.flush()


def step(name: str, progress: int, out: TextIO | None = None) -> None:
    print_json({"event": "step", "step": name, "progress": max(0, min(100, progress))}, out)


def done(out: TextIO | None = None, **extra: Any) -> None:
    print_json({"event": "done", "ok": True, **extra}, out)


def error(code: str, message: str, out: TextIO | None = None) -> None:
    print_json({"event": "error", "code": code, "message": message}, out)
