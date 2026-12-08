import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest

from compose_build import __main__ as cli
from compose_build import install

MAPPINGS = Path(__file__).parent.parent / "mappings.yaml"
BACKUP_NAME = re.compile(r"DefaultKeyBinding-\d{8}-\d{6}\.dict")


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
def run_install(capsys):
    def run(*argv):
        try:
            code = install.main([str(a) for a in argv])
        except SystemExit as exc:
            code = exc.code
        out, err = capsys.readouterr()
        return code, out, err
    return run


def files_under(folder):
    return sorted(p.relative_to(folder) for p in folder.rglob("*"))


def test_install_backs_up_then_puts_build_live(live, run_install):
    live.mkdir(parents=True)
    (live / "DefaultKeyBinding.dict").write_bytes(b"earlier dict\n")
    code, out, _ = run_install(MAPPINGS)
    assert code == 0
    built = (cli.REPO_ROOT / "build" / "DefaultKeyBinding.dict").read_bytes()
    assert (live / "DefaultKeyBinding.dict").read_bytes() == built
    backups = list((live / "backups").iterdir())
    assert len(backups) == 1
    assert BACKUP_NAME.fullmatch(backups[0].name)
    assert backups[0].read_bytes() == b"earlier dict\n"
    assert str(backups[0]) in out
    assert "reopen" in out


def test_install_entry_point_takes_no_output_option(scratch, tmp_path):
    out = tmp_path / "elsewhere.dict"
    env = {**os.environ, "HOME": str(scratch)}
    proc = subprocess.run(
        [sys.executable, "-m", "compose_build.install", str(MAPPINGS), "-o", str(out)],
        env=env, capture_output=True, text=True,
    )
    assert proc.returncode == 2
    assert not out.exists()
    assert files_under(scratch) == []


def test_tokens_after_double_dash_never_reach_the_build(scratch, tmp_path, run_install):
    out = tmp_path / "elsewhere.dict"
    code, _, _ = run_install(MAPPINGS, "--", "-o", out)
    assert code == 2
    assert not out.exists()
    assert not (cli.REPO_ROOT / "build" / "DefaultKeyBinding.dict").exists()
    assert files_under(scratch) == []


def test_refused_build_leaves_live_dict_and_backups(live, write_yaml, run_install):
    (live / "backups").mkdir(parents=True)
    (live / "DefaultKeyBinding.dict").write_bytes(b"live dict\n")
    (live / "backups" / "DefaultKeyBinding-20261201-120000.dict").write_bytes(b"old backup\n")
    before = {p: p.read_bytes() for p in live.rglob("*") if p.is_file()}
    owner = write_yaml("owner.yaml", "tm: ™\ntm: ™\n")
    code, _, _ = run_install(owner)
    assert code != 0
    assert {p: p.read_bytes() for p in live.rglob("*") if p.is_file()} == before


def test_install_without_live_dict_makes_no_backup(live, run_install):
    code, out, _ = run_install(MAPPINGS)
    assert code == 0
    built = (cli.REPO_ROOT / "build" / "DefaultKeyBinding.dict").read_bytes()
    assert (live / "DefaultKeyBinding.dict").read_bytes() == built
    assert not (live / "backups").exists()
    assert "no live dict" in out


def test_same_second_installs_keep_both_backups(live, write_yaml, run_install, monkeypatch):
    monkeypatch.setattr(install, "now", lambda: datetime(2026, 12, 8, 9, 30, 5))
    live.mkdir(parents=True)
    (live / "DefaultKeyBinding.dict").write_bytes(b"dict A\n")
    assert run_install(write_yaml("b.yaml", "tm: ™\n"))[0] == 0
    dict_b = (live / "DefaultKeyBinding.dict").read_bytes()
    assert run_install(write_yaml("c.yaml", "co: ©\n"))[0] == 0
    dict_c = (cli.REPO_ROOT / "build" / "DefaultKeyBinding.dict").read_bytes()
    assert dict_b != dict_c
    backups = live / "backups"
    assert sorted(p.name for p in backups.iterdir()) == [
        "DefaultKeyBinding-20261208-093005-2.dict",
        "DefaultKeyBinding-20261208-093005.dict",
    ]
    assert (backups / "DefaultKeyBinding-20261208-093005.dict").read_bytes() == b"dict A\n"
    assert (backups / "DefaultKeyBinding-20261208-093005-2.dict").read_bytes() == dict_b
    assert (live / "DefaultKeyBinding.dict").read_bytes() == dict_c


def test_failed_replace_leaves_old_live_dict_whole(live, run_install, monkeypatch):
    live.mkdir(parents=True)
    target = live / "DefaultKeyBinding.dict"
    target.write_bytes(b"old live dict\n")
    real_replace = os.replace

    def failing_replace(src, dst):
        if Path(dst) == target:
            raise OSError("replace failed")
        return real_replace(src, dst)

    monkeypatch.setattr(os, "replace", failing_replace)
    with pytest.raises(OSError, match="replace failed"):
        run_install(MAPPINGS)
    assert target.read_bytes() == b"old live dict\n"
    assert sorted(p.name for p in live.iterdir()) == ["DefaultKeyBinding.dict", "backups"]
    (backup,) = (live / "backups").iterdir()
    assert backup.read_bytes() == b"old live dict\n"
