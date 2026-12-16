"""The generated emoji cheat sheet, docs/emoji.html: every emoji sequence of mappings.yaml, on paper."""
import html
import re
from pathlib import Path

from compose_build import emoji
from compose_build.reader import read_file

ROOT = Path(__file__).parent.parent
MAPPINGS = ROOT / "mappings.yaml"
SHEET = ROOT / "docs" / "emoji.html"
SHOWN = re.compile(r'<kbd data-seq="([^"]*)" data-out="([^"]*)">(.*?)</kbd>')


def test_committed_sheet_is_what_the_generator_writes_now():
    current = emoji.text(emoji.groups(MAPPINGS)).encode("utf-8")
    assert current == SHEET.read_bytes(), "run `python -m compose_build.emoji` after changing an emoji"


def test_sheet_shows_every_emoji_sequence_and_nothing_else():
    # The emoji section as the build reads it: every entry after the file's last `# emoji` line.
    lines = MAPPINGS.read_text(encoding="utf-8").splitlines()
    start = max(n for n, line in enumerate(lines, 1) if line.strip() == "# emoji")
    entries, _ = read_file(MAPPINGS)
    expected = [(e.seq, e.value) for e in entries if e.line > start]
    assert len(expected) > 50
    shown = [tuple(html.unescape(part) for part in found) for found in SHOWN.findall(SHEET.read_text(encoding="utf-8"))]
    assert [(seq, out) for seq, out, _ in shown] == expected
    # A space is printed as a mark that can be seen on paper.
    assert all(printed == seq.replace(" ", "␣") for seq, _, printed in shown)
    assert ("bell ", "🔔", "bell␣") in shown
    assert SHEET.read_text(encoding="utf-8").count('class="page') == 1


def test_groups_follow_the_comments_and_empty_groups_are_left_out(write_yaml):
    src = write_yaml("m.yaml", 'tm: ™\n# emoji\nlol: 😂\n# faces\n":)": 🙂\n# people\n# animals \n"<3 ": ❤\n')
    found = emoji.groups(src)
    assert found == [("emoji", [("lol", "😂")]), ("faces", [(":)", "🙂")]), ("animals", [("<3 ", "❤")])]
    page = emoji.text(found)
    assert '<kbd data-seq="&lt;3 " data-out="❤">&lt;3␣</kbd>' in page
    assert "is the space bar" in page
    assert "is the space bar" not in emoji.text(found[:2])
    assert "People" not in page and "™" not in page


def test_entry_point_writes_the_sheet_under_the_root(monkeypatch, tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "mappings.yaml").write_bytes(MAPPINGS.read_bytes())
    monkeypatch.setattr(emoji, "REPO_ROOT", tmp_path)
    assert emoji.main() == 0
    assert (tmp_path / "docs" / "emoji.html").read_bytes() == SHEET.read_bytes()


def test_a_file_with_no_emoji_or_with_problems_is_refused(monkeypatch, tmp_path, capsys):
    (tmp_path / "docs").mkdir()
    existing = tmp_path / "docs" / "emoji.html"
    existing.write_bytes(b"old sheet")
    monkeypatch.setattr(emoji, "REPO_ROOT", tmp_path)
    for text, why in [
        ("tm: ™\n", "no `# emoji` comment"),
        ("tm: ™\n# emoji\n# faces\n", "nothing under `# emoji`"),
        ("# emoji\nlol: [1]\n", "expected text"),
    ]:
        (tmp_path / "mappings.yaml").write_text(text, encoding="utf-8")
        assert emoji.main() == 1
        err = capsys.readouterr().err
        assert "docs/emoji.html not written" in err and why in err
        assert existing.read_bytes() == b"old sheet"
