"""The generated pinyin.yaml (phase 6 D-01 to D-04). Letter values are pinned by hand in
tests/test_mappings.py, so this file does not repeat them."""
from pathlib import Path

from compose_build import pinyin
from compose_build.reader import read_file

COMMITTED = Path(__file__).parent.parent / "pinyin.yaml"


def test_generated_text_is_the_committed_file():
    assert pinyin.text().encode("utf-8") == COMMITTED.read_bytes()


def test_committed_file_reads_clean_with_48_entries():
    entries, problems = read_file(COMMITTED)
    assert problems == []
    assert len(entries) == 48


def test_entry_point_writes_the_same_bytes_under_the_root(monkeypatch, tmp_path):
    monkeypatch.setattr(pinyin, "REPO_ROOT", tmp_path)
    assert pinyin.main() == 0
    assert (tmp_path / "pinyin.yaml").read_bytes() == COMMITTED.read_bytes()


def test_a_pair_that_does_not_compose_is_refused(monkeypatch, tmp_path, capsys):
    # q plus a combining caron has no precomposed letter and stays two code points.
    monkeypatch.setattr(pinyin, "LEADS", pinyin.LEADS + [("caron", "v", "̌", "q")])
    monkeypatch.setattr(pinyin, "REPO_ROOT", tmp_path)
    existing = tmp_path / "pinyin.yaml"
    existing.write_bytes(b"old: file\n")
    assert pinyin.main() == 1
    err = capsys.readouterr().err
    assert "'q'" in err and "U+030C" in err
    assert existing.read_bytes() == b"old: file\n"
