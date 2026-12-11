"""The generated ipa.yaml: the SIL IPA keyboard behind a `[` lead."""
from pathlib import Path

from compose_build import ipa
from compose_build.reader import read_file

from test_mappings import sequences

ROOT = Path(__file__).parent.parent
COMMITTED = ROOT / "ipa.yaml"
LAYERS = [ROOT / name for name in ("mappings.yaml", "accents.yaml", "pinyin.yaml")]

# Written out by hand from the SIL table and the IPA chart, never derived from ipa.py.
PINS = {
    "[e=": "ə", "[s=": "ʃ", "[z=": "ʒ", "[n>": "ŋ", "[t=": "θ", "[d=": "ð", "[i=": "ɪ", "[u<": "ʊ",
    "[e<": "ɛ", "[o<": "ɔ", "[u>": "ʌ", "[a<": "æ", "[a=": "ɑ", "[r=": "ɹ", "[r>": "ɾ", "[?=": "ʔ",
    "[y<": "ɥ", "[h=": "ɥ", "[l~~": "ɫ",
    # From the keyboard source, where SIL's help tables disagree: `y=`, and `#12` as tones 1 then 2.
    "[y=": "ʏ", "[#12": "˨˧", "[#1.": "˨", "[#2.": "˧",
    # A superscript is `^` first.
    "[^h": "ʰ", "[^e=": "ᵊ", "[^?<": "ˤ",
    # A sequence another one starts with ends in `.`; the longest of a family does not.
    "[}.": "ˈ", "[}}": "ˌ", "[:.": "ː", "[::": "ˑ", "[!.": "ǃ", "[!=": "ǂ",
    "[~": "̃", "[$.": "̩", "[$$.": "̯", "[$$$": "̰",
    "[#4.": "˥", "[#40": "˥˩", "[@1.": "̀", "[@13.": "̌", "[@131": "᷈",
    "[[[[": "˞",
}


def test_generated_text_is_the_committed_file():
    assert ipa.text().encode("utf-8") == COMMITTED.read_bytes()


def test_committed_file_reads_clean_with_154_entries_behind_the_lead():
    entries, problems = read_file(COMMITTED)
    assert problems == []
    assert len(entries) == 154
    assert all(e.seq.startswith("[") for e in entries)
    assert {k: v for k, v in ((e.seq, e.value) for e in entries) if k in PINS} == PINS


def test_four_file_build_keeps_every_ipa_sequence(run, tmp_path):
    out = tmp_path / "DefaultKeyBinding.dict"
    code, _, err = run(*LAYERS, COMMITTED, "-o", out)
    assert code == 0
    assert str(COMMITTED) not in err  # nothing of the layer dropped or merged
    seqs = sequences(out)
    assert sum(k.startswith("[") for k in seqs) == 154
    assert {k: seqs[k] for k in PINS} == PINS


def test_entry_point_writes_the_same_bytes_under_the_root(monkeypatch, tmp_path):
    monkeypatch.setattr(ipa, "REPO_ROOT", tmp_path)
    assert ipa.main() == 0
    assert (tmp_path / "ipa.yaml").read_bytes() == COMMITTED.read_bytes()


def test_a_sequence_held_twice_is_refused(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(ipa, "TABLE", ipa.TABLE + [("extra", [("e=", "0259", "schwa again")])])
    monkeypatch.setattr(ipa, "REPO_ROOT", tmp_path)
    existing = tmp_path / "ipa.yaml"
    existing.write_bytes(b"old: file\n")
    assert ipa.main() == 1
    assert "'[e='" in capsys.readouterr().err
    assert existing.read_bytes() == b"old: file\n"
