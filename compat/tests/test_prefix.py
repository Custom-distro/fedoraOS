import pytest

from fedoraos_compat import prefix


def test_status_lifecycle():
    assert prefix.status("demo") == "not_installed"
    prefix.create("demo")
    assert prefix.status("demo") == "broken"  # created but install not finished
    prefix.mark_installed("demo")
    assert prefix.status("demo") == "installed"
    assert prefix.delete("demo") is True
    assert prefix.status("demo") == "not_installed"
    assert prefix.delete("demo") is False


def test_delete_refuses_paths_outside_prefixes():
    with pytest.raises(ValueError):
        prefix.delete("../escape")
