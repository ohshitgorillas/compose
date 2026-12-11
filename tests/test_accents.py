"""The generated accents.yaml (phase 5 D-02, D-04, D-05)."""
from pathlib import Path

from compose_build import accents
from compose_build.reader import read_file

COMMITTED = Path(__file__).parent.parent / "accents.yaml"


def test_generated_text_is_the_committed_file():
    assert accents.text().encode("utf-8") == COMMITTED.read_bytes()


def test_committed_file_reads_clean_with_46_entries():
    entries, problems = read_file(COMMITTED)
    assert problems == []
    assert len(entries) == 46


def test_entry_point_writes_the_same_bytes_under_the_root(monkeypatch, tmp_path):
    monkeypatch.setattr(accents, "REPO_ROOT", tmp_path)
    assert accents.main() == 0
    assert (tmp_path / "accents.yaml").read_bytes() == COMMITTED.read_bytes()


def test_a_pair_that_does_not_compose_is_refused(monkeypatch, tmp_path, capsys):
    # q plus a combining cedilla has no precomposed letter and stays two code points.
    monkeypatch.setattr(accents, "LEADS", accents.LEADS + [("cedilla", ",", "̧", "q")])
    monkeypatch.setattr(accents, "REPO_ROOT", tmp_path)
    existing = tmp_path / "accents.yaml"
    existing.write_bytes(b"old: file\n")
    assert accents.main() == 1
    err = capsys.readouterr().err
    assert "'q'" in err and "U+0327" in err
    assert existing.read_bytes() == b"old: file\n"
