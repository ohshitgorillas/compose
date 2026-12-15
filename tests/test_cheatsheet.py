"""The printed cheat sheets in docs/: the IPA sheet shows every ipa.yaml sequence, whole."""
import html
import re
from pathlib import Path

from compose_build import ipa

DOCS = Path(__file__).parent.parent / "docs"
SHOWN = re.compile(r'<kbd[^>]* data-seq="([^"]*)" data-out="([^"]*)">(.*?)</kbd>')
SPACER = re.compile(r"</?i>")  # the sheet sets repeated `_` and `~` apart so they can be counted


def test_ipa_sheet_shows_every_sequence_whole_with_its_symbol():
    shown = [
        tuple(html.unescape(SPACER.sub("", part)) for part in found)
        for found in SHOWN.findall((DOCS / "ipa.html").read_text(encoding="utf-8"))
    ]
    expected = {seq: value for _, rows in ipa.sequences() for seq, value, _ in rows}
    assert {seq: out for seq, out, _ in shown} == expected
    assert all(out == expected[seq] for seq, out, _ in shown)
    # What is printed is the whole sequence from the Compose key, never its tail.
    assert all(printed == "§" + seq for seq, _, printed in shown)


def test_main_sheet_is_one_page_with_no_ipa():
    text = (DOCS / "cheatsheet.html").read_text(encoding="utf-8")
    assert text.count('class="page') == 1
    assert "ipa" not in text.lower()
    assert "<h2>Greek: <kbd>;</kbd>" in text
