"""The hand-written cyrillic.yaml: Russian and Ukrainian behind a `]` lead."""
import html
import re
from pathlib import Path

import yaml

from test_mappings import sequences

ROOT = Path(__file__).parent.parent
CYRILLIC = ROOT / "cyrillic.yaml"
LAYERS = [ROOT / name for name in ("mappings.yaml", "accents.yaml", "pinyin.yaml", "ipa.yaml")]

RUSSIAN = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
UKRAINIAN = "абвгґдеєжзиіїйклмнопрстуфхцчшщьюя"
PINS = {
    "]d": "д", "]h": "х", "]w": "щ", "]x": "ь", "]q": "ъ", "]ya": "я", "]yy": "ы", "]yo": "ё",
    "]=z": "ж", "]=c": "ч", "]=s": "ш", "]=e": "э", "]ye": "є", "]yi": "ї", "]=i": "і", "]=g": "ґ",
    "]Ya": "Я", "]YA": "Я", "]=Z": "Ж",
}


def test_both_alphabets_build_whole_on_top_of_the_other_layers(run, tmp_path):
    below, out = tmp_path / "below.dict", tmp_path / "all.dict"
    assert run(*LAYERS, "-o", below)[0] == 0
    code, _, err = run(*LAYERS, CYRILLIC, "-o", out)
    assert code == 0
    assert str(CYRILLIC) not in err  # nothing dropped or merged
    before, after = sequences(below), sequences(out)
    added = {seq: value for seq, value in after.items() if seq not in before}
    assert {seq: after[seq] for seq in before} == before
    assert all(seq.startswith("]") for seq in added)
    letters = set(RUSSIAN + UKRAINIAN)
    assert set(added.values()) == letters | {letter.upper() for letter in letters}
    assert {seq: added[seq] for seq in PINS} == PINS


def test_cheat_sheet_shows_every_lowercase_sequence():
    text = (ROOT / "docs" / "cheatsheet.html").read_text(encoding="utf-8")
    section = text.split("<h2>Cyrillic:")[1].split("</section>")[0]
    shown = re.findall(r">([^<>]+)(?:</span>)?<small>([^<]+)</small>", section)
    pairs = yaml.safe_load(CYRILLIC.read_text(encoding="utf-8"))
    assert {"]" + html.unescape(seq): letter for letter, seq in shown} == {
        seq: letter for seq, letter in pairs.items() if seq == seq.lower()
    }
