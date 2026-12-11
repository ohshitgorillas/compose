"""Pin the owner's real mappings.yaml and its attic against the 27ab56b baseline."""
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


def expected_from_baseline():
    """The baseline's sequences, less upsilon and the attic, with the six repaired values.
    read_file refuses the six private-use values, so they are added here, not read."""
    baseline, _ = read_file(BASELINE)
    expected = {e.seq: e.value for e in baseline}  # the two baseline `chi` both insert χ
    for gone in ATTIC_KEYS | {"upsilon"}:
        del expected[gone]
    assert REPAIRED.keys().isdisjoint(expected)
    expected.update(REPAIRED)
    return expected


# RFC 1345 lead letters, in Greek code-point order (phase 4 D-02).
GREEK_LEADS = "abgdezyhiklmncoprstufxqw"
RETIRED_GREEK_NAMES = {
    "alpha", "beta", "gamma", "Gamma", "delta", "Delta", "epsilon", "zeta",
    "iota", "kappa", "lambda", "Lambda", "mu", "nu", "pi", "Pi", "rho",
    "sigma", "Sigma", "tau", "phi", "Phi", "chi",
    "theta", "Theta",  # retired after v1.0 so `th` can give thorn; θ is `*h`
}


def greek_by_lead():
    """`*` plus each lead: U+03B1-U+03C9 less final sigma, U+0391-U+03A9 less U+03A2."""
    lower = [chr(c) for c in range(0x3B1, 0x3CA) if c != 0x3C2]
    upper = [chr(c) for c in range(0x391, 0x3AA) if c != 0x3A2]
    entries = {"*" + k: v for k, v in zip(GREEK_LEADS, lower)}
    entries.update({"*" + k.upper(): v for k, v in zip(GREEK_LEADS, upper)})
    return entries


def owner_expected():
    """The sequences of mappings.yaml: the baseline less what left, Greek by lead, `sum`, and the
    letters added after v1.0."""
    expected = expected_from_baseline()
    assert len(expected) == 185
    for gone in RETIRED_GREEK_NAMES:
        del expected[gone]
    greek = greek_by_lead()
    assert len(greek) == 48 and greek.keys().isdisjoint(expected)
    expected.update(greek)
    expected["sum"] = "\u2211"
    # `~n` and `~N` moved to accents.yaml (phase 5 D-06); the letter-first `n~` and `N~` left
    # after v1.0, so ñ and Ñ are only `~n` and `~N`.
    del expected["~n"], expected["~N"], expected["n~"], expected["N~"]
    # Written by code point, never read from mappings.yaml: å Å ø Ø ł Ł đ Đ ð Ð þ Þ.
    added = {
        "oa": "\u00e5", "oA": "\u00c5", "/o": "\u00f8", "/O": "\u00d8", "/l": "\u0142",
        "/L": "\u0141", "/d": "\u0111", "/D": "\u0110", "dh": "\u00f0", "DH": "\u00d0",
        "th": "\u00fe", "TH": "\u00de",
    }
    assert added.keys().isdisjoint(expected)
    expected.update(added)
    # Money puts the symbol first after v1.0: `|c` `-L` `=E` `=Y` replace `c|` `L-` `E=` `Y=`.
    for gone in ("c|", "L-", "E=", "Y="):
        del expected[gone]
    money = {"|c": "\u00a2", "-L": "\u00a3", "=E": "\u20ac", "=Y": "\u00a5"}
    assert money.keys().isdisjoint(expected)
    expected.update(money)
    # The forward-delete key is `del` after v1.0, replacing `delete`.
    del expected["delete"]
    assert "del" not in expected
    expected["del"] = "\u2326"
    # Halves and quarters added after v1.0.
    halves = {"12": "\u00bd", "14": "\u00bc", "34": "\u00be"}
    assert halves.keys().isdisjoint(expected)
    expected.update(halves)
    # Helium isotopes added after v1.0: a superscript mass number, then He.
    isotopes = {"3h": "\u00b3He", "4h": "\u2074He"}
    assert isotopes.keys().isdisjoint(expected)
    expected.update(isotopes)
    # Identical to / defined as, added after v1.0, typed either way round like `=/` and `/=`.
    identical = {"=-": "\u2261", "-=": "\u2261"}
    assert identical.keys().isdisjoint(expected)
    expected.update(identical)
    # More math added after v1.0: integral, partial, proportional, increment, element of, perpendicular.
    math = {
        "int": "\u222b", "part": "\u2202", "prop": "\u221d", "inc": "\u2206",
        "elem": "\u2208", "perp": "\u22a5",
    }
    assert math.keys().isdisjoint(expected)
    expected.update(math)
    # Deuterium, uranium, argon and lead added after v1.0. Superscripts by code point:
    # 0 U+2070, 2 U+00B2, 3 U+00B3, 4-8 U+2074-U+2078.
    more_isotopes = {
        "2h": "\u00b2H", "8u": "\u00b2\u00b3\u2078U", "5u": "\u00b2\u00b3\u2075U",
        "40a": "\u2074\u2070Ar",
        "4p": "\u00b2\u2070\u2074Pb", "5p": "\u00b2\u2070\u2075Pb", "6p": "\u00b2\u2070\u2076Pb",
        "7p": "\u00b2\u2070\u2077Pb", "8p": "\u00b2\u2070\u2078Pb",
    }
    assert more_isotopes.keys().isdisjoint(expected)
    expected.update(more_isotopes)
    # Thorium added after v1.0: 0t gives 230Th, 2t gives 232Th.
    thorium = {"0t": "\u00b2\u00b3\u2070Th", "2t": "\u00b2\u00b3\u00b2Th"}
    assert thorium.keys().isdisjoint(expected)
    expected.update(thorium)
    return expected


def test_built_dict_is_the_baseline_less_what_left(built):
    seqs = sequences(built)
    assert seqs == owner_expected()
    assert {k: seqs[k] for k in ("*y", "*h", "*c", "*q", "*w", "*W", "*S", "sum")} == {
        "*y": "\u03b7", "*h": "\u03b8", "*c": "\u03be", "*q": "\u03c8",
        "*w": "\u03c9", "*W": "\u03a9", "*S": "\u03a3", "sum": "\u2211",
    }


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
    pins = {
        "'e": "é", "`a": "à", '"u': "ü", '"Y': "Ÿ", ",c": "ç", "^o": "ô", "~n": "ñ",
        "ss": "ß", "SS": "ẞ", "ae": "æ", "AE": "Æ", "oe": "œ", "OE": "Œ",
    }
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
    pins = {
        "_<": "≤", "_>": "≥", "'e": "é", "va": "ǎ", "vE": "Ě", "vv": "ǚ", "vV": "Ǚ", "`o": "ò",
    }
    assert {k: seqs[k] for k in pins} == pins
