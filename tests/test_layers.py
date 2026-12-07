import re

from conftest import plutil_json


def dropped(err, path):
    """Sequences reported as dropped from `path`."""
    return set(re.findall(rf"^{re.escape(str(path))}:\d+: dropped '([^']*)'", err, re.M))


def test_owner_wins_exact_and_shadowed(run, write_yaml, tmp_path):
    owner = write_yaml("owner.yaml", "win: ✌\n")
    lower = write_yaml("lower.yaml", "wine: 🍷\nwin: x\n")
    out = tmp_path / "out.dict"
    code, _, err = run(owner, lower, "-o", out)
    assert code == 0
    assert plutil_json(out)["§"]["w"]["i"]["n"] == ["insertText:", "✌"]
    assert dropped(err, lower) == {"win", "wine"}


def test_lower_prefix_of_owner_is_dropped(run, write_yaml, tmp_path):
    owner = write_yaml("owner.yaml", "abc: 1\n")
    lower = write_yaml("lower.yaml", "ab: 2\nzz: 3\n")
    out = tmp_path / "out.dict"
    code, _, err = run(owner, lower, "-o", out)
    assert code == 0
    assert dropped(err, lower) == {"ab"}
    assert f"conflicts with 'abc' at {owner}:1" in err
    tree = plutil_json(out)["§"]
    assert tree["a"]["b"]["c"] == ["insertText:", "1"]
    assert tree["z"]["z"] == ["insertText:", "3"]


def test_owner_problems_and_drops_are_both_listed(run, write_yaml, tmp_path):
    owner = write_yaml("owner.yaml", "a: 1\nab: 2\n")
    lower = write_yaml("lower.yaml", "abc: 3\n")
    out = tmp_path / "out.dict"
    code, _, err = run(owner, lower, "-o", out)
    assert code == 1
    assert "'a' shadows 'ab'" in err
    assert dropped(err, lower) == {"abc"}
    assert not out.exists()


def test_higher_lower_file_wins(run, write_yaml, tmp_path):
    owner = write_yaml("owner.yaml", "zz: 0\n")
    l1 = write_yaml("l1.yaml", "ab: 1\n")
    l2 = write_yaml("l2.yaml", "ab: 2\nabc: 3\n")
    out = tmp_path / "out.dict"
    code, _, err = run(owner, l1, l2, "-o", out)
    assert code == 0
    assert plutil_json(out)["§"]["a"]["b"] == ["insertText:", "1"]
    assert dropped(err, l2) == {"ab", "abc"}
    assert f"conflicts with 'ab' at {l1}:1" in err


def test_same_character_in_two_lower_files_is_merged(run, write_yaml, tmp_path):
    owner = write_yaml("owner.yaml", "zz: 0\n")
    l1 = write_yaml("l1.yaml", "\"'a\": á\n")
    l2 = write_yaml("l2.yaml", "\"'a\": á\n")
    out = tmp_path / "out.dict"
    code, _, err = run(owner, l1, l2, "-o", out)
    assert code == 0
    assert plutil_json(out)["§"]["'"] == {"a": ["insertText:", "á"]}
    assert "dropped" not in err
    assert f"{l2}:1: merged duplicate \"'a\", same as {l1}:1" in err


def test_dropped_entry_causes_no_further_drop(run, write_yaml, tmp_path):
    owner = write_yaml("owner.yaml", "wine: 🍷\n")
    l1 = write_yaml("l1.yaml", "win: ✌\n")
    l2 = write_yaml("l2.yaml", "winter: ❄\n")
    out = tmp_path / "out.dict"
    code, _, err = run(owner, l1, l2, "-o", out)
    assert code == 0
    assert dropped(err, l1) == {"win"}
    assert dropped(err, l2) == set()
    assert plutil_json(out)["§"]["w"]["i"]["n"]["t"]["e"]["r"] == ["insertText:", "❄"]


def test_earlier_line_wins_within_a_lower_file(run, write_yaml, tmp_path):
    owner = write_yaml("owner.yaml", "zz: 0\n")
    lower = write_yaml("lower.yaml", "ab: 1\na: 2\n")
    out = tmp_path / "out.dict"
    code, _, err = run(owner, lower, "-o", out)
    assert code == 0
    assert dropped(err, lower) == {"a"}
    assert plutil_json(out)["§"]["a"]["b"] == ["insertText:", "1"]
