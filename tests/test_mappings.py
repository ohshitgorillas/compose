"""Hold the build to the owner's real mappings.yaml, and its attic to the 27ab56b baseline."""
from pathlib import Path

import pytest

from compose_build.reader import read_file
from conftest import plutil_json, plutil_lint

ROOT = Path(__file__).parent.parent
MAPPINGS = ROOT / "mappings.yaml"
ATTIC = ROOT / "attic.yaml"
ACCENTS = ROOT / "accents.yaml"
PINYIN = ROOT / "pinyin.yaml"
BASELINE = Path(__file__).parent / "fixtures" / "mappings-27ab56b.yaml"

ATTIC_KEYS = {
    "bee", "beer", "rain", "rainbow", "sun", "sunflower", "win", "wine",
    "ssh", "octo", "orange", "mushroom", "chili",
}


@pytest.fixture
def built(run, tmp_path):
    out = tmp_path / "DefaultKeyBinding.dict"
    code, _, err = run(MAPPINGS, "-o", out)
    assert code == 0
    assert err == ""
    return out


ESCAPED = "^~$@#\\"


def unescape(key):
    """A dict key as typed: the emitter writes `\\^` for `^` and `\\\\` for `\\` (phase 5 D-01)."""
    if len(key) == 2 and key[0] == "\\" and key[1] in ESCAPED:
        return key[1]
    return key


def flatten(tree, prefix=""):
    """The dict tree as {sequence as typed: inserted text}."""
    flat = {}
    for raw, node in tree.items():
        key = unescape(raw)
        if isinstance(node, dict):
            flat.update(flatten(node, prefix + key))
        else:
            assert node[0] == "insertText:"
            flat[prefix + key] = node[1]
    return flat


def sequences(path):
    return flatten(plutil_json(path)["§"])


def test_owner_file_builds_clean(built):
    assert plutil_lint(built).returncode == 0


def test_clashing_emoji_are_gone_and_short_names_work(built):
    seqs = sequences(built)
    assert ATTIC_KEYS.isdisjoint(seqs)
    assert {k: seqs[k] for k in ("ss", "oc", "or")} == {
        "ss": "ß", "oc": "©", "or": "®",
    }


def test_attic_holds_the_baseline_entries():
    entries, problems = read_file(ATTIC)
    assert problems == []
    baseline, _ = read_file(BASELINE)
    expected = sorted((e.seq, e.value) for e in baseline if e.seq in ATTIC_KEYS)
    assert len(expected) == 13
    assert sorted((e.seq, e.value) for e in entries) == expected


REPAIRED = {
    "times": "×", "~=": "≈", "=~": "≈",
    "/=": "≠", "=/": "≠", "SS": "ẞ",
}


def test_blank_values_have_real_characters(built):
    seqs = sequences(built)
    assert {k: seqs[k] for k in REPAIRED} == REPAIRED


@pytest.mark.parametrize("path", [MAPPINGS, ATTIC], ids=lambda p: p.name)
def test_files_hold_no_private_use_character(path):
    text = path.read_text(encoding="utf-8")
    assert [hex(ord(c)) for c in text if 0xE000 <= ord(c) <= 0xF8FF] == []


def owner_expected():
    """The sequences of mappings.yaml as its owner wrote them. That file changes whenever the owner
    wants a sequence renamed, so the build is held to the file, never to a copy kept here."""
    entries, problems = read_file(MAPPINGS)
    assert problems == []
    return {e.seq: e.value for e in entries}


def test_built_dict_holds_every_owner_sequence(built):
    expected = owner_expected()
    assert expected
    assert sequences(built) == expected


# Written out by hand, never derived from accents.yaml or unicodedata (phase 5 D-04).
ACCENT_ROWS = [
    ("'", "aeioucnszylrAEIOUCNSZYLR", "áéíóúćńśźýĺŕÁÉÍÓÚĆŃŚŹÝĹŔ"),
    ("`", "aeuAEU", "àèùÀÈÙ"),
    ("^", "aeioucghjswyAEIOUCGHJSWY", "âêîôûĉĝĥĵŝŵŷÂÊÎÔÛĈĜĤĴŜŴŶ"),
    ('"', "aeiouyAEIOUY", "äëïöüÿÄËÏÖÜŸ"),
    ("~", "aeinouvyAEINOUVY", "ãẽĩñõũṽỹÃẼĨÑÕŨṼỸ"),
    (",", "cstgklnrCSTGKLNR", "çşţģķļņŗÇŞŢĢĶĻŅŖ"),
    ("v", "cdglnrstzCDGLNRSTZ", "čďǧľňřšťžČĎǦĽŇŘŠŤŽ"),
]


def accents_expected():
    expected = {}
    for lead, bases, letters in ACCENT_ROWS:
        assert len(bases) == len(letters)
        expected.update({lead + b: l for b, l in zip(bases, letters)})
    expected.update({"??": "\u00bf", "!!": "\u00a1"})
    return expected


def all_keys(tree):
    for key, node in tree.items():
        yield key
        if isinstance(node, dict):
            yield from all_keys(node)


def test_layered_build_with_accents(run, tmp_path):
    out = tmp_path / "DefaultKeyBinding.dict"
    code, _, err = run(MAPPINGS, ACCENTS, "-o", out)
    assert (code, err) == (0, "")  # no accent entry dropped or merged
    raw = plutil_json(out)["§"]
    seqs = flatten(raw)
    accent = accents_expected()
    assert accent.keys().isdisjoint(owner_expected())
    assert seqs == {**owner_expected(), **accent}
    pins = {"'e": "é", "`a": "à", '"u': "ü", '"Y': "Ÿ", ",c": "ç", "^o": "ô", "~n": "ñ"}
    assert {k: seqs[k] for k in pins} == pins
    # The raw keys, before unescaping (phase 5 D-01).
    assert {"\\^", "\\~"} <= raw.keys() and "\\~" in raw["="]
    assert set(ESCAPED).isdisjoint(all_keys(raw))  # no bare key at any level


def test_keys_stay_as_typed(built):
    seqs = sequences(built)
    assert (seqs["No"], seqs["00"], seqs["03"]) == ("№", "‰", "↉")


# Written out by hand, never derived from pinyin.yaml or unicodedata (phase 5 D-04, phase 6 D-07).
# The base `v`/`V` stands for ü/Ü; the ü letters are U+01D6 U+01D8 U+01DA U+01DC and the Ü letters
# U+01D5 U+01D7 U+01D9 U+01DB.
PINYIN_ROWS = [
    ("_", "aeiouvAEIOUV", "āēīōūǖĀĒĪŌŪǕ"),
    ("'", "aeiouvAEIOUV", "áéíóúǘÁÉÍÓÚǗ"),
    ("v", "aeiouvAEIOUV", "ǎěǐǒǔǚǍĚǏǑǓǙ"),
    ("`", "aeiouvAEIOUV", "àèìòùǜÀÈÌÒÙǛ"),
]


def pinyin_expected():
    expected = {}
    for lead, bases, letters in PINYIN_ROWS:
        assert len(bases) == len(letters)
        expected.update({lead + b: l for b, l in zip(bases, letters)})
    assert len(expected) == 48
    return expected


def test_layered_build_with_pinyin(run, tmp_path):
    out = tmp_path / "DefaultKeyBinding.dict"
    code, _, err = run(MAPPINGS, ACCENTS, PINYIN, "-o", out)
    assert code == 0
    notes = err.splitlines()
    assert len(notes) == 16  # the 16 letters accents.yaml also holds, merged (phase 6 D-01)
    for note in notes:
        assert note.startswith(f"{PINYIN}:")
        assert "merged duplicate" in note and f"same as {ACCENTS}:" in note
        assert "dropped" not in note
    seqs = flatten(plutil_json(out)["§"])
    pinyin = pinyin_expected()
    assert seqs == {**owner_expected(), **accents_expected(), **pinyin}
    assert len(pinyin.keys() - accents_expected().keys()) == 32
    pins = {"'e": "é", "va": "ǎ", "vE": "Ě", "vv": "ǚ", "vV": "Ǚ", "`o": "ò"}
    assert {k: seqs[k] for k in pins} == pins
