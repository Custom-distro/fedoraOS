import pytest

from fedoraos_compat import recipes
from fedoraos_compat.events import APP_NOT_FOUND, INVALID_RECIPE, CompatError

VALID = {
    "id": "demo",
    "name": "Demo",
    "support": "works",
    "download": {"url": "https://example.com/demo.zip", "type": "zip"},
    "executable": "demo.exe",
}


def test_all_repo_recipes_are_valid():
    found = recipes.load_all()
    assert "streamerbot" in found
    assert "valorant" in found


def test_parse_valid_recipe_defaults():
    r = recipes.parse_recipe(VALID)
    assert r.runner == "wine"
    assert r.prefix_arch == "win64"
    assert r.winetricks == []


@pytest.mark.parametrize(
    "change",
    [
        {"id": "Bad ID"},
        {"support": "maybe"},
        {"runner": "dosbox"},
        {"support": "partial"},  # partial without reason
        {"download": None},
        {"executable": None},
        {"winetricks": "dotnet48"},
    ],
)
def test_invalid_recipes_are_rejected(change):
    data = {**VALID, **change}
    data = {k: v for k, v in data.items() if v is not None}
    with pytest.raises(CompatError) as exc:
        recipes.parse_recipe(data)
    assert exc.value.code == INVALID_RECIPE


def test_unsupported_needs_only_reason():
    r = recipes.parse_recipe({"id": "x", "name": "X", "support": "unsupported", "reason": "anti-cheat"})
    assert r.download is None


def test_file_name_must_match_id(tmp_path):
    path = tmp_path / "other.yaml"
    path.write_text("id: demo\nname: Demo\nsupport: unsupported\nreason: r\n")
    with pytest.raises(CompatError):
        recipes.load_recipe_file(path)


def test_get_unknown_app():
    with pytest.raises(CompatError) as exc:
        recipes.get("does-not-exist")
    assert exc.value.code == APP_NOT_FOUND
