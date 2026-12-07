import pytest

from compose_build import __main__ as cli
from compose_build.emit import CollisionError, build_tree
from compose_build.reader import Entry
from conftest import plutil_json, plutil_lint


def test_yaml_typed_keys_stay_separate(write_yaml, run, tmp_path):
    src = write_yaml("m.yaml", "No: №\n00: ‰\n13: ⅓\non: a\nyes: b\n")
    out = tmp_path / "out.dict"
    code, _, _ = run(src, "-o", out)
    assert code == 0
    tree = plutil_json(out)["§"]
    assert tree["N"]["o"] == ["insertText:", "№"]
    assert tree["0"]["0"] == ["insertText:", "‰"]
    assert tree["1"]["3"] == ["insertText:", "⅓"]
    assert tree["o"]["n"] == ["insertText:", "a"]
    assert tree["y"]["e"]["s"] == ["insertText:", "b"]
    assert set(tree) == {"N", "0", "1", "o", "y"}


def test_default_output_is_repo_build_not_cwd(write_yaml, run, tmp_path, monkeypatch):
    root, cwd = tmp_path / "repo", tmp_path / "cwd"
    root.mkdir()
    cwd.mkdir()
    src = write_yaml("m.yaml", "tm: ™\n")
    monkeypatch.setattr(cli, "REPO_ROOT", root)
    monkeypatch.chdir(cwd)
    code, _, _ = run(src)
    assert code == 0
    out = root / "build" / "DefaultKeyBinding.dict"
    lint = plutil_lint(out)
    assert lint.returncode == 0 and lint.stdout.rstrip().endswith("OK")
    assert list(cwd.iterdir()) == []


def test_live_keybindings_folder_is_a_usage_error(write_yaml, run, tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    live = tmp_path / "Library" / "KeyBindings"
    src = write_yaml("m.yaml", "tm: ™\n")
    code, _, err = run(src, "-o", live / "DefaultKeyBinding.dict")
    assert code == 2
    assert "KeyBindings" in err
    assert not live.exists()


def test_live_folder_guard_ignores_case(write_yaml, run, tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    live = tmp_path / "Library" / "KeyBindings"
    live.mkdir(parents=True)
    (live / "DefaultKeyBinding.dict").write_text("{}", encoding="utf-8")
    bad = write_yaml("bad.yaml", "a: 1\nab: 2\n")
    code, _, err = run(bad, "-o", tmp_path / "library" / "keybindings" / "DefaultKeyBinding.dict")
    assert code == 2
    assert "KeyBindings" in err
    assert (live / "DefaultKeyBinding.dict").read_text(encoding="utf-8") == "{}"


def test_output_path_option(write_yaml, run, tmp_path):
    src = write_yaml("m.yaml", "tm: ™\n")
    out = tmp_path / "nested" / "x.dict"
    code, _, _ = run(src, "-o", out)
    assert code == 0
    assert plutil_json(out)["§"]["t"]["m"] == ["insertText:", "™"]


def test_two_files_merge_into_one_dict(write_yaml, run, tmp_path):
    a = write_yaml("a.yaml", "tm: ™\n")
    b = write_yaml("b.yaml", "cc: ©\n")
    out = tmp_path / "out.dict"
    assert run(a, b, "-o", out)[0] == 0
    tree = plutil_json(out)["§"]
    assert tree["t"]["m"] == ["insertText:", "™"]
    assert tree["c"]["c"] == ["insertText:", "©"]


@pytest.mark.parametrize("seqs", [("ab", "abc"), ("abc", "ab"), ("ab", "ab")])
def test_builder_refuses_colliding_sequences(seqs):
    entries = [Entry(s, "x", "f", i + 1) for i, s in enumerate(seqs)]
    with pytest.raises(CollisionError, match="ab"):
        build_tree(entries)
