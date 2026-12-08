import os
import subprocess
import sys
from pathlib import Path

import pytest

from compose_build import __main__ as cli
from compose_build import install, restore

MAPPINGS = Path(__file__).parent.parent / "mappings.yaml"


@pytest.fixture(autouse=True)
def scratch(tmp_path, monkeypatch):
    """Point HOME and the build's repo root at scratch folders, so no test reaches the real
    ~/Library/KeyBindings or the repo's build/ by omission (D-07)."""
    home, repo = tmp_path / "home", tmp_path / "repo"
    home.mkdir()
    repo.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setattr(cli, "REPO_ROOT", repo)
    return home


@pytest.fixture
def live(scratch):
    return scratch / "Library" / "KeyBindings"


@pytest.fixture
def run_restore(capsys):
    def run():
        code = restore.main([])
        out, err = capsys.readouterr()
        return code, out, err
    return run


def snapshot(folder):
    return {p.name: p.read_bytes() for p in folder.iterdir()}


def test_restore_puts_the_backup_back_twice(live, run_restore, capsys):
    live.mkdir(parents=True)
    (live / "DefaultKeyBinding.dict").write_bytes(b"earlier dict\n")
    assert install.main([str(MAPPINGS)]) == 0
    capsys.readouterr()
    backups = live / "backups"
    before = snapshot(backups)
    (name, earlier), = before.items()
    for _ in range(2):
        code, out, _ = run_restore()
        assert code == 0
        assert (live / "DefaultKeyBinding.dict").read_bytes() == earlier == b"earlier dict\n"
        assert snapshot(backups) == before
        assert str(backups / name) in out
        assert "reopen" in out


def test_newest_is_latest_stamp_then_highest_suffix(live, run_restore):
    backups = live / "backups"
    backups.mkdir(parents=True)
    for name in [
        "DefaultKeyBinding-20261207-235959-11.dict",
        "DefaultKeyBinding-20261208-093005.dict",
        "DefaultKeyBinding-20261208-093005-2.dict",
        "DefaultKeyBinding-20261208-093005-9.dict",
        "DefaultKeyBinding-20261208-093005-10.dict",
        ".DS_Store",
    ]:
        (backups / name).write_bytes(name.encode())
    code, out, _ = run_restore()
    assert code == 0
    newest = "DefaultKeyBinding-20261208-093005-10.dict"
    assert (live / "DefaultKeyBinding.dict").read_bytes() == newest.encode()
    assert str(backups / newest) in out
