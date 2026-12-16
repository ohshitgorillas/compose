# Task: more-sequences

Add the sequences the owner approved on 15 Dec 2026, after a comparison with X11 Compose,
WinCompose and other macOS compose sets. Each was checked free of exact and prefix clashes
against mappings.yaml, accents.yaml, pinyin.yaml and ipa.yaml.

## 1. Accents from the generator

- Files: src/compose_build/accents.py, accents.yaml
- Action: new leads, each generated in both cases by NFC: ogonek `,` + a e (ą ę Ą Ę),
  dot above `.` + z e (ż ė Ż Ė), double acute `=` + o u (ő ű Ő Ű), ring `o` + u (ů Ů).
  `.i` ı and `.I` İ are stated by code point, since i + U+0307 does not compose to one code point.
  Regenerate accents.yaml.
- Verify: `pytest tests/test_accents.py` passes; accents.yaml holds `",a": ą`, `".Z": Ż`, `"=U": Ű`,
  `"oU": Ů`, `".i": ı`, `".I": İ`. Testing scope: the existing generated-equals-committed and
  reads-clean tests cover this; no new test.

## 2. mappings.yaml

- Files: mappings.yaml, docs/emoji.html (regenerated)
- Action: punctuation `**` • `.-` · `P!` ¶; math `min` − (U+2212), `all` ∀ `ex` ∃ `empty` ∅
  `not` ¬ `and` ∧ `cup` ∪ `sub` ⊂ `grad` ∇ `prod` ∏ `!e` ∉, `=>` ⇒ `<=` ⇐ `<>` ↔;
  isotopes `7s` ¹⁴⁷Sm `9a` ³⁹Ar; emoji `tada` 🎉 `hmm` 🤔 `sweat` 😅.
- Verify: the full build of all four files reports no conflict and the full suite passes,
  including the emoji sheet tests after `python -m compose_build.emoji`.

## 3. Cheat sheet and README

- Files: docs/cheatsheet.html, README.md
- Action: the main sheet shows every new non-emoji sequence in its section; README's summary
  table names a few.
- Verify: the sheet prints to one letter page (headless Chrome PDF has 1 page); the suite passes.

## Outcome

- Shipped ba813c6 (accent generator: ogonek, dot above, double acute, ring, `.i` ı `.I` İ; the hand-written
  expected table in tests/test_mappings.py grew to match), 02b2910 (mappings.yaml and the emoji sheet),
  17ec4a9 (curly quotes `<'` `>'` `<"` `>"` `,,`, added mid-task at the owner's word; cheat sheet and README).
- Deviation: the cheat sheet overflowed to two pages. Ogonek joined the cedilla row, stroke, dot above,
  double acute and ring share one row, Punctuation and Keys went to three columns, Isotopes moved ahead
  of Math and row padding tightened. Headless Chrome prints it to one page; 81 tests pass.
- Not added: `ang` (U+212B is canonically the same as Å, which `oA` already gives).
