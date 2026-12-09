"""Type Compose sequences through AppKit against a scratch build of the real files (phase 5 D-03).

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

# Unshifted, none of the escaped characters, and prefix-free against every real sequence.
SENTINEL = ("qz", "sentinel-5")

EXPECTED = {
    "'e": "é", '"U': "Ü", ",c": "ç", "^o": "ô", "~n": "ñ", "`a": "à", "^O": "Ô", "~N": "Ñ",
    "??": "¿", "!!": "¡", "^2": "²", "~=": "≈", "=~": "≈", "n~": "ñ", "*l": "λ",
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
    code, _, err = run(MAPPINGS, ACCENTS, sentinel, "-o", out)
    assert (code, err) == (0, "")
    seqs = list(EXPECTED) + [seq]
    typed = type_sequences(key_probe, home, seqs)
    assert dict(zip(seqs, typed)) == {**EXPECTED, seq: value}
