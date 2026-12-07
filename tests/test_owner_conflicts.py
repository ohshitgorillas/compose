import ast
import re
from pathlib import Path

import pytest

from compose_build import __main__ as cli
from conftest import plutil_json

FIXTURE = Path(__file__).parent / "fixtures" / "mappings-27ab56b.yaml"
REPR = r"""('(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")"""


def duplicates(err):
    return {ast.literal_eval(m) for m in re.findall(rf"duplicate {REPR}", err)}


def shadows(err):
    return {
        (ast.literal_eval(a), ast.literal_eval(b))
        for a, b in re.findall(rf"{REPR} shadows {REPR}", err)
    }


@pytest.mark.parametrize("earlier_build", [False, True])
def test_baseline_mappings_are_refused(run, tmp_path, write_yaml, earlier_build):
    out = tmp_path / "out.dict"
    if earlier_build:
        assert run(write_yaml("ok.yaml", "tm: ™\n"), "-o", out)[0] == 0
        assert out.exists()
    code, _, err = run(FIXTURE, "-o", out)
    assert code == 1
    assert not out.exists()
    assert duplicates(err) == {"chi"}
    assert shadows(err) == {
        ("bee", "beer"), ("chi", "chili"), ("mu", "mushroom"), ("oc", "octo"),
        ("or", "orange"), ("rain", "rainbow"), ("ss", "ssh"), ("sun", "sunflower"),
        ("up", "upsilon"), ("win", "wine"),
    }
    assert re.search(rf"{re.escape(str(FIXTURE))}:93: duplicate 'chi'", err)
    assert re.search(rf"{re.escape(str(FIXTURE))}:111: duplicate 'chi'", err)


def test_same_value_duplicate_is_refused(run, write_yaml, tmp_path):
    src = write_yaml("m.yaml", "tm: ™\ntm: ™\n")
    code, _, err = run(src, "-o", tmp_path / "out.dict")
    assert code == 1
    assert duplicates(err) == {"tm"}


def test_same_line_duplicate_is_refused(run, write_yaml, tmp_path):
    out = tmp_path / "out.dict"
    assert run(write_yaml("ok.yaml", "tm: ™\n"), "-o", out)[0] == 0
    src = write_yaml("m.yaml", "{tm: x, tm: y}\n")
    code, _, err = run(src, "-o", out)
    assert code == 1
    assert duplicates(err) == {"tm"}
    assert f"{src}:1: duplicate 'tm', also at line 1" in err
    assert not out.exists()


def test_non_adjacent_prefix_is_reported(run, write_yaml, tmp_path):
    src = write_yaml("m.yaml", "a: 1\nx: 2\nabc: 3\n")
    code, _, err = run(src, "-o", tmp_path / "out.dict")
    assert code == 1
    assert shadows(err) == {("a", "abc")}
    assert f"{src}:1: 'a' shadows 'abc' at line 3" in err


def test_refusal_removes_default_output(run, write_yaml, tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "REPO_ROOT", tmp_path)
    out = tmp_path / "build" / "DefaultKeyBinding.dict"
    assert run(write_yaml("ok.yaml", "tm: ™\n"))[0] == 0
    assert out.exists()
    assert run(write_yaml("bad.yaml", "a: 1\nab: 2\n"))[0] == 1
    assert not out.exists()


def test_refusal_leaves_a_directory_alone(run, write_yaml, tmp_path):
    out = tmp_path / "out.dict"
    out.mkdir()
    code, _, err = run(write_yaml("bad.yaml", "a: 1\nab: 2\n"), "-o", out)
    assert code == 1
    assert out.is_dir()
    assert "directory" in err


def test_conflict_free_owner_file_builds(run, write_yaml, tmp_path):
    out = tmp_path / "out.dict"
    code, _, err = run(write_yaml("m.yaml", "ab: 1\nac: 2\nb: 3\n"), "-o", out)
    assert code == 0
    assert err == ""
    assert plutil_json(out)["§"]["a"]["c"] == ["insertText:", "2"]
