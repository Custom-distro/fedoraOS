from pathlib import Path

import pytest

APPS_DIR = Path(__file__).resolve().parents[1] / "apps"


@pytest.fixture(autouse=True)
def isolated_env(tmp_path, monkeypatch):
    """Every test uses the repo's recipes and a throwaway data/cache folder."""
    monkeypatch.setenv("FEDORAOS_APPS_DIRS", str(APPS_DIR))
    monkeypatch.setenv("FEDORAOS_DATA_HOME", str(tmp_path / "data"))
    monkeypatch.setenv("FEDORAOS_CACHE_HOME", str(tmp_path / "cache"))
    return tmp_path
