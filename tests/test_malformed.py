import pytest

from conftest import plutil_json


def refused(run, write_yaml, tmp_path, text, *, lower=None):
    """Build `text` (as owner, or as the lower file under a clean owner); return stderr."""
    out = tmp_path / "out.dict"
    path = write_yaml("bad.yaml", text)
    files = [path] if lower is None else [write_yaml("owner.yaml", "zz: 0\n"), path]
    code, _, err = run(*files, "-o", out)
    assert code == 1
    assert not out.exists()
    assert "Traceback" not in err
    return path, err


def test_empty_value_names_file_and_line(run, write_yaml, tmp_path):
    path, err = refused(run, write_yaml, tmp_path, "a:\n")
    assert f"{path}:1: 'a' value is empty" in err


@pytest.mark.parametrize("text, line, expect", [
    ('x: 1\nb: ""\n', 2, "'b' value is empty"),
    ("c: !!int 5\n", 1, "'c' value has tag tag:yaml.org,2002:int"),
    ("d: [x]\n", 1, "'d' value is a sequence"),
    ("- x\n- y\n", 1, "root is a sequence, expected a mapping"),
    ("a: [\n", 2, "not valid YAML"),
    ("ok: 1\n*a: α\n", 2, "not valid YAML"),
])
def test_malformed_shapes_are_reported(run, write_yaml, tmp_path, text, line, expect):
    path, err = refused(run, write_yaml, tmp_path, text)
    assert f"{path}:{line}: {expect}" in err


def test_non_utf8_file_is_reported(run, write_yaml, tmp_path):
    out = tmp_path / "out.dict"
    assert run(write_yaml("ok.yaml", "tm: ™\n"), "-o", out)[0] == 0
    path = tmp_path / "latin1.yaml"
    path.write_bytes("a: 1\nb: caf\u00e9\n".encode("latin-1"))
    code, _, err = run(path, "-o", out)
    assert code == 1
    assert f"{path}:2: not UTF-8 (byte 0xe9)" in err
    assert "Traceback" not in err
    assert not out.exists()


def test_surrogate_escape_is_reported(run, write_yaml, tmp_path):
    path, err = refused(run, write_yaml, tmp_path, 'ok: 1\njoy: "\\uD83D\\uDE02"\n')
    assert f"{path}:2: 'joy' value holds a surrogate escape" in err


def test_missing_file_is_reported(run, write_yaml, tmp_path):
    out = tmp_path / "out.dict"
    assert run(write_yaml("ok.yaml", "tm: ™\n"), "-o", out)[0] == 0
    missing = tmp_path / "nope.yaml"
    code, _, err = run(missing, "-o", out)
    assert code == 1
    assert f"{missing}: cannot read: No such file or directory" in err
    assert "Traceback" not in err
    assert not out.exists()


def test_malformed_lower_file_refuses_the_build(run, write_yaml, tmp_path):
    path, err = refused(run, write_yaml, tmp_path, "ok: 1\nbad:\n", lower=True)
    assert f"{path}:2: 'bad' value is empty" in err


def test_typed_tilde_is_text(run, write_yaml, tmp_path):
    out = tmp_path / "out.dict"
    code, _, _ = run(write_yaml("m.yaml", "t: ~\n"), "-o", out)
    assert code == 0
    assert plutil_json(out)["§"]["t"] == ["insertText:", "~"]


@pytest.mark.parametrize("escape, cp", [
    ("\\uE000", "U+E000"),
    ("\\uF8FF", "U+F8FF"),
    ("\\U000F0000", "U+F0000"),
    ("\\U0010FFFD", "U+10FFFD"),
])
def test_private_use_value_is_reported(run, write_yaml, tmp_path, escape, cp):
    path, err = refused(run, write_yaml, tmp_path, f'ok: 1\ntimes: "x{escape}"\n')
    assert f"{path}:2: 'times' value holds private-use character {cp}" in err
