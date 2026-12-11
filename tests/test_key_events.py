"""Type Compose sequences through AppKit against a scratch build of the real files (phase 5 D-03,
phase 6 D-06).

A plutil-level pin does not prove a lead fires, so this types `§` and each sequence into an
NSTextView through tests/key_probe.swift. The dict lives in a scratch home named by
CFFIXED_USER_HOME; the sentinel, which only the scratch dict holds, proves that dict was the one read.
"""
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent.parent
MAPPINGS = ROOT / "mappings.yaml"
ACCENTS = ROOT / "accents.yaml"
PINYIN = ROOT / "pinyin.yaml"
IPA = ROOT / "ipa.yaml"

# Unshifted, none of the escaped characters, and prefix-free against every real sequence.
SENTINEL = ("qz", "sentinel-5")

EXPECTED = {
    "'e": "é", '"U': "Ü", ",c": "ç", "^o": "ô", "~n": "ñ", "`a": "à", "^O": "Ô", "~N": "Ñ",
    "??": "¿", "!!": "¡", "^2": "²", "~=": "≈", "=~": "≈", ";l": "λ",
    # Pinyin (phase 6 D-06); `va`, `vi` and `vv` are roadmap SC3's nǐ hǎo and lǚ.
    "_a": "ā", "va": "ǎ", "vE": "Ě", "vi": "ǐ", "vv": "ǚ", "vV": "Ǚ", "_V": "Ǖ", "'v": "ǘ",
    "`v": "ǜ", "`V": "Ǜ", "`i": "ì", "`o": "ò", "_<": "≤",
    # IPA behind `[`: the escaped `@ # $ ^ ~`, the other shifted marks, and the `.` terminator.
    "[e=": "ə", "[n>": "ŋ", "[?=": "ʔ", "[!.": "ǃ", "[l~~": "ɫ", "[^h": "ʰ", "[^e=": "ᵊ",
    "[@.": "\u030a", "[@&": "\u035c", "[#4.": "˥", "[#40": "˥˩", "[#&": "\u0361",
    "[$.": "\u0329", "[$$$": "\u0330", "[%%%": "\u0324", "[{{{{": "\u033c", "[*.": "\u0308",
    "[+.": "\u031f", "[____": "\u031c", "[~": "\u0303", "[}.": "ˈ", "[}}": "ˌ", "[:.": "ː",
    "[[[[": "˞", "[]].": "ʼ", "[]]]": "\u031a",
}


def type_sequences(probe, home, seqs):
    done = subprocess.run(
        [str(probe)], input=json.dumps(seqs), capture_output=True, text=True, encoding="utf-8",
        timeout=60, env={**os.environ, "CFFIXED_USER_HOME": str(home)},
    )
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def test_leads_fire_when_typed(run, write_yaml, key_probe, tmp_path):
    seq, value = SENTINEL
    sentinel = write_yaml("sentinel.yaml", f"{seq}: {value}\n")
    home = tmp_path / "home"
    out = home / "Library" / "KeyBindings" / "DefaultKeyBinding.dict"
    code, _, err = run(MAPPINGS, ACCENTS, PINYIN, IPA, sentinel, "-o", out)
    assert code == 0
    # Superseded by design, not a regression: the empty-stderr pin of phase 5 is now the 16
    # merge notes of the letters pinyin.yaml shares with accents.yaml (phase 6 D-01, D-06).
    notes = err.splitlines()
    assert len(notes) == 16
    assert all(
        str(PINYIN) in n and "merged duplicate" in n and str(ACCENTS) in n and "dropped" not in n
        for n in notes
    )
    seqs = list(EXPECTED) + [seq]
    typed = type_sequences(key_probe, home, seqs)
    assert dict(zip(seqs, typed)) == {**EXPECTED, seq: value}
