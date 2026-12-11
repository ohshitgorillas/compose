"""python -m compose_build.ipa

Write ipa.yaml at the repo root, wherever the command is run from: the International Phonetic
Alphabet as `[` then the keystrokes of SIL's IPA keyboard (help.keyman.com/keyboard/sil_ipa, version
1.8.7), a lower layer below pinyin.yaml. `[e=` is ə, `[s=` is ʃ, `[n>` is ŋ. The table leaves out
the rows SIL marks withdrawn, superseded or not IPA usage, and the letters that type themselves.
Where the help page's tables disagree, the keyboard source (sil_ipa.kmn) decides: ʏ is `y=` and
`#12` is ˨˧.

Two changes from SIL keep every sequence typable, since the dict has no timeout:
- A superscript is `^` and then the symbol's keystrokes (`[^h` ʰ, `[^e=` ᵊ). SIL types the `^`
  last, which would make `e=` a prefix of `e=^`.
- A sequence that another sequence starts with ends in `.` (`[}.` ˈ beside `[}}` ˌ), so SIL's
  repeat-press marks and tone numbers stay apart.

A table that still holds one sequence twice, or one inside another, refuses the run and leaves the
file as it was.
"""
import sys
import unicodedata

from .__main__ import REPO_ROOT
from .accents import _key

LEAD = "["
SUPERSCRIPT = "^"
TERMINATOR = "."

# (section, [(SIL keystrokes, code points, description)]). A superscript row holds the symbol's
# keystrokes with SIL's trailing `^`.
TABLE = [
    ("consonants", [
        ("b>", "0253", "voiced bilabial implosive"),
        ("B=", "0299", "voiced bilabial trill"),
        ("b=", "03B2", "voiced bilabial fricative"),
        ("c=", "00E7", "voiceless palatal fricative"),
        ("c<", "0255", "voiceless alveolo-palatal fricative"),
        ("d>", "0257", "voiced dental or alveolar implosive"),
        ("d<", "0256", "voiced retroflex plosive"),
        ("d=", "00F0", "voiced dental fricative"),
        ("g<", "0261", "voiced velar plosive"),
        ("g>", "0260", "voiced velar implosive"),
        ("G=", "0262", "voiced uvular plosive"),
        ("G>", "029B", "voiced uvular implosive"),
        ("g=", "0263", "voiced velar fricative"),
        ("h>", "0127", "voiceless pharyngeal fricative"),
        ("h<", "0266", "voiced glottal fricative"),
        ("H>", "0267", "simultaneous voiceless postalveolar and velar fricative"),
        ("y<", "0265", "voiced labial-palatal approximant"),
        ("h=", "0265", "voiced labial-palatal approximant"),
        ("H=", "029C", "voiceless epiglottal fricative"),
        ("j<", "029D", "voiced palatal fricative"),
        ("j=", "025F", "voiced palatal plosive"),
        ("j>", "0284", "voiced palatal implosive"),
        ("l~~", "026B", "velarized voiced dental or alveolar lateral approximant"),
        ("l=", "026C", "voiceless dental or alveolar lateral fricative"),
        ("l<", "026D", "voiced retroflex lateral approximant"),
        ("L=", "029F", "voiced velar lateral approximant"),
        ("l>", "026E", "voiced dental or alveolar lateral fricative"),
        ("m>", "0271", "voiced labiodental nasal"),
        ("w>", "0270", "voiced velar approximant"),
        ("n=", "0272", "voiced palatal nasal"),
        ("n>", "014B", "voiced velar nasal"),
        ("n<", "0273", "voiced retroflex nasal"),
        ("N=", "0274", "voiced uvular nasal"),
        ("p=", "0298", "bilabial click"),
        ("f=", "0278", "voiceless bilabial fricative"),
        ("r>", "027E", "voiced dental or alveolar tap"),
        ("L>", "027A", "voiced alveolar lateral flap"),
        ("r<", "027D", "voiced retroflex flap"),
        ("r=", "0279", "voiced dental or alveolar approximant"),
        ("R<", "027B", "voiced retroflex approximant"),
        ("R=", "0280", "voiced uvular trill"),
        ("R>", "0281", "voiced uvular fricative"),
        ("s<", "0282", "voiceless retroflex fricative"),
        ("s=", "0283", "voiceless postalveolar fricative"),
        ("t<", "0288", "voiceless retroflex plosive"),
        ("t=", "03B8", "voiceless dental fricative"),
        ("v<", "2C71", "labiodental flap"),
        ("v=", "028B", "voiced labiodental approximant"),
        ("w=", "028D", "voiceless labial-velar fricative"),
        ("x=", "03C7", "voiceless uvular fricative"),
        ("L<", "028E", "voiced palatal lateral approximant"),
        ("z>", "0291", "voiced alveolo-palatal fricative"),
        ("z<", "0290", "voiced retroflex fricative"),
        ("z=", "0292", "voiced postalveolar fricative"),
        ("?=", "0294", "glottal plosive"),
        ("?<", "0295", "voiced pharyngeal fricative or approximant"),
        ("Q=", "02A1", "epiglottal plosive"),
        ("Q<", "02A2", "voiced epiglottal fricative or approximant"),
        ("!<", "01C0", "dental click"),
        ("!", "01C3", "(post)alveolar click"),
        ("!=", "01C2", "palatoalveolar click"),
        ("!>", "01C1", "alveolar lateral click"),
    ]),
    ("vowels", [
        ("a>", "0250", "near-open central vowel"),
        ("a=", "0251", "open back unrounded vowel"),
        ("o=", "0252", "open back rounded vowel"),
        ("a<", "00E6", "near-open front unrounded vowel"),
        ("e=", "0259", "mid central vowel"),
        ("E=", "0258", "close-mid central unrounded vowel"),
        ("e<", "025B", "open-mid front unrounded vowel"),
        ("e>", "025C", "open-mid central unrounded vowel"),
        ("O<", "025E", "open-mid central rounded vowel"),
        ("O>", "0264", "close-mid back unrounded vowel"),
        ("I=", "0268", "close central unrounded vowel"),
        ("i=", "026A", "near-close near-front unrounded vowel"),
        ("u=", "026F", "close back unrounded vowel"),
        ("O=", "0275", "close-mid central rounded vowel"),
        ("o>", "00F8", "close-mid front rounded vowel"),
        ("E<", "0153", "open-mid front rounded vowel"),
        ("E>", "0276", "open front rounded vowel"),
        ("o<", "0254", "open-mid back rounded vowel"),
        ("U=", "0289", "close central rounded vowel"),
        ("u<", "028A", "near-close near-back rounded vowel"),
        ("u>", "028C", "open-mid back unrounded vowel"),
        ("y=", "028F", "near-close near-front rounded vowel"),
    ]),
    ("superscripts", [
        ("e=^", "1D4A", "mid central vowel release"),
        ("g=^", "02E0", "velarized"),
        ("h^", "02B0", "aspirated"),
        ("j^", "02B2", "palatalized"),
        ("l^", "02E1", "lateral release"),
        ("n^", "207F", "nasal release"),
        ("R>^", "02B6", "uvularized"),
        ("t=^", "1DBF", "voiceless dental fricative release"),
        ("v=^", "1DB9", "labiodentalized"),
        ("w^", "02B7", "labialized"),
        ("x^", "02E3", "voiceless velar fricative release"),
        ("?<^", "02E4", "pharyngealized"),
    ]),
    ("diacritics", [
        ("]]", "02BC", "ejective"),
        ("%", "0325", "voiceless"),
        ("@", "030A", "voiceless"),
        ("%%", "032C", "voiced"),
        ("%%%", "0324", "breathy voiced"),
        ("$$$", "0330", "creaky voiced"),
        ("{{{{", "033C", "linguolabial"),
        ("{", "032A", "dental"),
        ("{{", "033A", "apical"),
        ("{{{", "033B", "laminal"),
        ("++++", "0339", "more rounded"),
        ("____", "031C", "less rounded"),
        ("+", "031F", "advanced"),
        ("_", "0320", "retracted"),
        ("*", "0308", "centralized"),
        ("**", "033D", "mid-centralized"),
        ("+++", "0318", "advanced tongue root"),
        ("___", "0319", "retracted tongue root"),
        ("[[[", "02DE", "rhoticity"),
        ("~", "0303", "nasalized"),
        ("]]]", "031A", "no audible release"),
        ("++", "031D", "raised"),
        ("__", "031E", "lowered"),
        ("$", "0329", "syllabic"),
        ("$$", "032F", "non-syllabic"),
        ("#&", "0361", "affricate or double articulation"),
        ("@&", "035C", "affricate or double articulation"),
    ]),
    ("suprasegmentals", [
        ("}", "02C8", "primary stress"),
        ("}}", "02CC", "secondary stress"),
        (":", "02D0", "length mark"),
        ("::", "02D1", "half-length"),
        ("***", "0306", "extra-short"),
        (".=", "2016", "major (intonation) group"),
        ("#=", "203F", "linking (absence of a break)"),
    ]),
    ("tones", [
        ("#>>", "2197", "global rise"),
        ("#<<", "2198", "global fall"),
        ("@4", "030B", "extra high level"),
        ("@3", "0301", "high level"),
        ("@2", "0304", "mid level"),
        ("@1", "0300", "low level"),
        ("@0", "030F", "extra low level"),
        ("#<", "A71C", "downstep"),
        ("#>", "A71B", "upstep"),
        ("#4", "02E5", "extra high level"),
        ("#3", "02E6", "high level"),
        ("#2", "02E7", "mid level"),
        ("#1", "02E8", "low level"),
        ("#0", "02E9", "extra low level"),
        ("@13", "030C", "rising contour"),
        ("@31", "0302", "falling contour"),
        ("@23", "1DC4", "high rising contour"),
        ("@12", "1DC5", "low rising contour"),
        ("@131", "1DC8", "rising-falling contour"),
        ("#04", "02E9 02E5", "rising contour"),
        ("#40", "02E5 02E9", "falling contour"),
        ("#24", "02E7 02E5", "high rising contour"),
        ("#12", "02E8 02E7", "low rising contour"),
        ("#141", "02E8 02E5 02E8", "rising-falling contour"),
    ]),
]

HEADER = """\
# Generated by `python -m compose_build.ipa` from the SIL IPA keyboard table; do not edit by hand.
# A lower layer: build with `python -m compose_build mappings.yaml accents.yaml pinyin.yaml ipa.yaml`.
# `[` then SIL's keystrokes. A superscript is `^` first; a sequence another one starts with ends in `.`.
"""


class NotTypable(ValueError):
    pass


def _starts_another(keys, every):
    return any(k != keys and k.startswith(keys) for k in every)


def sequences():
    """[(section, [(sequence, value, description)])] with the lead, the superscript order and the
    terminators applied."""
    moved = [
        (section, [
            (SUPERSCRIPT + keys[:-1] if keys.endswith(SUPERSCRIPT) else keys, points, description)
            for keys, points, description in rows
        ])
        for section, rows in TABLE
    ]
    every = [keys for _, rows in moved for keys, _, _ in rows]
    out = [
        (section, [
            (
                LEAD + keys + (TERMINATOR if _starts_another(keys, every) else ""),
                "".join(chr(int(p, 16)) for p in points.split()),
                description,
            )
            for keys, points, description in rows
        ])
        for section, rows in moved
    ]
    final = [seq for _, rows in out for seq, _, _ in rows]
    for seq in final:
        if any(other.startswith(seq) for other in final if other is not seq):
            raise NotTypable(f"{seq!r} is another sequence or the start of one")
    return out


def _value(text):
    """Quoted; a combining mark is written as an escape, since alone it would sit on the quote."""
    if any(unicodedata.combining(ch) for ch in text):
        return '"' + "".join(f"\\u{ord(ch):04X}" for ch in text) + '"'
    return f'"{text}"'


def text():
    lines = [HEADER]
    for section, rows in sequences():
        lines.append(f"# {section}")
        lines += [f"{_key(seq)}: {_value(value)}  # {note}" for seq, value, note in rows]
    return "\n".join(lines) + "\n"


def main():
    try:
        out = text()
    except NotTypable as exc:
        print(f"ipa.yaml not written: {exc}", file=sys.stderr)
        return 1
    (REPO_ROOT / "ipa.yaml").write_bytes(out.encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
