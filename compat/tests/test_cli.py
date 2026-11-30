import json

from fedoraos_compat import cli, prefix


def run(capsys, *argv):
    code = cli.main(list(argv))
    out = capsys.readouterr().out.strip().splitlines()
    return code, [json.loads(line) for line in out]


def test_list_json(capsys):
    code, lines = run(capsys, "list", "--json")
    assert code == 0
    apps = {a["id"]: a for a in lines[0]["apps"]}
    assert apps["streamerbot"]["status"] == "not_installed"
    assert apps["valorant"]["support"] == "unsupported"
    assert "reason" in apps["valorant"]


def test_list_shows_installed(capsys):
    prefix.create("streamerbot")
    prefix.mark_installed("streamerbot")
    _, lines = run(capsys, "list", "--json")
    apps = {a["id"]: a for a in lines[0]["apps"]}
    assert apps["streamerbot"]["status"] == "installed"


def test_info_json(capsys):
    code, lines = run(capsys, "info", "streamerbot", "--json")
    assert code == 0
    assert lines[0]["id"] == "streamerbot"
    assert lines[0]["prefix"].endswith("prefixes/streamerbot")


def test_unknown_app_gives_error_event(capsys):
    code, lines = run(capsys, "info", "nope", "--json")
    assert code == 1
    assert lines[-1] == {"event": "error", "code": "APP_NOT_FOUND",
                         "message": "No app with id 'nope'"}


def test_install_not_implemented_yet(capsys):
    code, lines = run(capsys, "install", "streamerbot", "--json")
    assert code == 1
    assert lines[-1]["code"] == "NOT_IMPLEMENTED"
