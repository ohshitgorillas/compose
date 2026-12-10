---
phase: 6
plan: 1
requirements:
  - PIN-01
  - PIN-02
files:
  - src/compose_build/pinyin.py
  - pinyin.yaml
  - tests/test_pinyin.py
  - tests/test_mappings.py
  - tests/test_key_events.py
---

# Phase 6: Pinyin tones - Plan 1: Pinyin tone letters as a third generated layer

## Goal

Every pinyin tone letter, ü included, is two keys, with `v` as the caron lead and `v` standing for ü.

## Must be true when done

- `python -m compose_build mappings.yaml accents.yaml pinyin.yaml` exits 0. Its stderr holds exactly 16 lines, each a `merged duplicate` note naming `pinyin.yaml` and then `accents.yaml`, and no line contains `dropped`. In the built dict, read with `plutil -convert json` and with the key escapes removed, `_`, `'`, `v` and `` ` `` plus each of a e i o u A E I O U insert the 40 macron, acute, caron and grave letters (`_a` ā, `va` ǎ, `vE` Ě, `` `o `` ò).
- In that dict, `_v`, `'v`, `vv` and `` `v `` insert ǖ ǘ ǚ ǜ (U+01D6 U+01D8 U+01DA U+01DC), and `_V`, `'V`, `vV` and `` `V `` insert Ǖ Ǘ Ǚ Ǜ (U+01D5 U+01D7 U+01D9 U+01DB).
- That dict holds exactly 285 sequences: the 253 of `python -m compose_build mappings.yaml accents.yaml` plus the 32 pinyin letters `accents.yaml` lacks. Each of the 253 keeps its value, including `_<` ≤, `_>` ≥ and `'e` é. The two-file build still exits 0 with empty stderr and 253 sequences.
- The suite's key-event check builds the three files plus its sentinel into a scratch home named by `CFFIXED_USER_HOME`. Typing `§` and then `_a`, `va`, `vE`, `vi`, `vv`, `vV`, `_V`, `'v`, `` `v ``, `` `V ``, `` `i ``, `` `o `` and `_<` gives ā ǎ Ě ǐ ǚ Ǚ Ǖ ǘ ǜ Ǜ ì ò ≤. The Phase 5 sequences still type their Phase 5 values, the sentinel types its value, and nothing under `~/Library/KeyBindings` is read or written.
- Running `python -m compose_build.pinyin` again leaves `pinyin.yaml` byte-identical, and a test asserts that the generator's output equals the committed file. A pair that does not compose to one code point makes the generator exit non-zero and leaves `pinyin.yaml` as it was.
- The test suite passes with at least 85% line and 85% branch coverage over `src/`.
- (human-verify: needs the owner typing in a restarted TextEdit) After `python -m compose_build.install mappings.yaml accents.yaml pinyin.yaml` and a restart of TextEdit, the owner types `nǐ hǎo` and `lǚ` using `§vi`, `§va` and `§vv` for the tone letters. This check is optional by the owner's decision of 2026-12-08 on Phase 3 AC5, carried forward in CONTEXT D-08. /cad-verify records it `skipped` with that decision as the reason unless the owner runs it, and does not ask again.

## Context

- D-01: `pinyin.yaml` is generated, committed, sits at the repo root, and holds all 48 letters, including the 16 `accents.yaml` already has; it loads as the layer below `accents.yaml`, and the build merges the 16 with notes. D-02 and D-03 fix the 48 letters and the NFC rule, with `v`/`V` standing for ü/Ü as a base and `v` as the only caron lead. D-04: every key is quoted. D-05: `_` and `v` fire unescaped, so `emit.py` is not touched. D-06 moves the key-event check to three files. D-07 keeps the Phase 5 two-file pin and the 44-entry pin as they are and adds a hand-written three-file pin.
- Patterns to follow: `src/compose_build/accents.py` (`compose`, `NotComposed`, `_key`, `text`, `main`, `REPO_ROOT` from `__main__`) and `tests/test_accents.py`. Owner-file pins live in `tests/test_mappings.py` (`flatten`, `owner_expected`, `accents_expected`, `ACCENT_ROWS`, `all_keys`, `test_layered_build_with_accents`). The merge note text comes from `src/compose_build/conflicts.py` `resolve_layers`.
- Out of scope: any change to `reader.py`, `conflicts.py`, `__main__.py`, `emit.py`, `install.py`, `restore.py`, `live.py`, `accents.py`, `accents.yaml`, `mappings.yaml`, `attic.yaml`, `tests/key_probe.swift`, `tests/conftest.py` or `.github/workflows/test.yml`. Also out: toned ê, ń ň ǹ, m̀ ḿ, the attic entries, and the REQUIREMENTS traceability rows.

## Tasks

### Task 1: Generate pinyin.yaml from Unicode data

- **Files:** src/compose_build/pinyin.py, pinyin.yaml, tests/test_pinyin.py
- **Action:** Add a module run as `python -m compose_build.pinyin` that writes `pinyin.yaml` under `REPO_ROOT` from `compose_build.__main__`, wherever the command is run from, and commit the file it writes. Follow `accents.py`'s shape: a module docstring citing phase 6 D-01 to D-04, a table of leads, the whole text built before anything is written, and an entry point that prints the refusal to stderr, returns 1 and leaves the existing file untouched when any pair fails to compose, or writes the bytes and returns 0. Import `compose`, `NotComposed` and `_key` from `accents.py` and use them as they are, so the composition rule, the refusal and the quoting (phase 4 D-03, phase 6 D-04) are the same code. Do not edit `accents.py`; changing it or `accents.yaml` is out of scope.

  The 48 entries, per D-02 and D-03: four leads, `_` with U+0304 (macron), `'` with U+0301 (acute), `v` with U+030C (caron) and `` ` `` with U+0300 (grave), each on the bases a e i o u v and their capitals. The key is the lead followed by the base as typed, so the base `v` and `V` appear in keys as `v` and `V`. The letter is `compose` of the real base letter and the mark, where the `v` base composes from ü (U+00FC) and the `V` base from Ü (U+00DC). Composing from u plus the tone mark plus a diaeresis gives a different result, so the ü letters must start from the precomposed ü or Ü. The `v` lead stays lower case for capital bases (`vE` Ě, `vV` Ǚ); there is no `V` lead. Write none of the 48 tone letters into the module as a literal, as `accents.py` writes none of its letters (phase 5 D-05). State the ü and Ü bases by code point.

  My choice for the planner's-discretion items in CONTEXT's flagged assumptions: write the file in lead order (macron, acute, caron, grave), with a `# <name>` comment line before each group, and within a group the six lower-case bases a e i o u v and then the six capitals. Begin with a header comment in the style of `accents.yaml`'s, saying the file is generated by `python -m compose_build.pinyin` from Unicode data and is not to be edited by hand, that it is a lower layer built with `python -m compose_build mappings.yaml accents.yaml pinyin.yaml`, and that the higher files win any conflict.

  Add `tests/test_pinyin.py` on the pattern of `tests/test_accents.py`. It asserts that the generator's text, encoded UTF-8, equals the committed file's bytes. It asserts that `read_file` reads the committed file with no problems and 48 entries. It asserts that the entry point, with the root it writes under monkeypatched to a tmp dir as `tests/test_accents.py` does for `accents.REPO_ROOT`, returns 0 and writes the committed bytes there. It asserts the refusal: substitute one pair with no precomposed letter, such as q with the caron mark, into the generator's lead table. Then the entry point returns 1, stderr names the base and the mark's code point, and a pre-existing file in the patched root keeps its bytes. Leave the per-letter values to Task 2's hand-written pin, so this file does not duplicate it.
- **Verify:** `.venv/bin/pytest tests/test_pinyin.py tests/test_accents.py` passes. Copy `pinyin.yaml` to a scratch path, run `.venv/bin/python -m compose_build.pinyin`, and `cmp` with the copy exits 0. `grep` finds the lines `"vv": ǚ`, `"vV": Ǚ`, `"_v": ǖ`, `` "`V": Ǜ `` and `"vE": Ě` in `pinyin.yaml`, and no key starting `"V`. Run from the repo root, so the notes carry the relative paths, `.venv/bin/python -m compose_build mappings.yaml accents.yaml pinyin.yaml -o <scratch>/d.dict` exits 0, and its stderr has exactly 16 lines. Each line starts with `pinyin.yaml:` and contains `merged duplicate` and `same as accents.yaml:`, and `grep -c dropped` over it prints 0. `.venv/bin/python -m compose_build mappings.yaml accents.yaml -o <scratch>/e.dict` still exits 0 with empty stderr. This tracer proves the layer through the real CLI at this commit, before the pins land.

  Testing scope:
  - Outcomes: AC5. The generator's output is the committed file, a rerun is byte-identical, the file reads clean with 48 entries, and a non-composing pair refuses without writing.
  - Already covered: `compose` and `NotComposed` by `tests/test_accents.py`, and the merge of an identical lower entry by `tests/test_layers.py` `test_same_character_in_two_lower_files_is_merged`.
  - Added: the four `test_pinyin.py` tests above, and nothing else. Letter values are pinned once, by hand, in Task 2.
  - Falsifiable: composing ü from u, a capital `V` lead, a stale committed file, or writing before the refusal makes a test or the checks above fail.

### Task 2: Pin the three-file layered build

- **Files:** tests/test_mappings.py (`ACCENT_ROWS`, `accents_expected`, `test_layered_build_with_accents`, `flatten`, `all_keys`)
- **Action:** Per D-07, add a three-file pin and leave `test_layered_build_with_accents`, `ACCENT_ROWS` and `accents_expected` exactly as they are, with the two-file build, empty stderr and 253 sequences. Also leave `tests/test_accents.py`'s 44-entry pin as it is. Add a path constant for `pinyin.yaml` beside `ACCENTS`, and a hand-written table of the 48 pinyin letters in the shape of `ACCENT_ROWS`, with a comment that it is written out by hand and never derived from `pinyin.yaml` or `unicodedata` (phase 5 D-04, carried by phase 6 D-07). The rows, bases `aeiouvAEIOUV` in that order, are: `_` āēīōūǖĀĒĪŌŪǕ, `'` áéíóúǘÁÉÍÓÚǗ, `v` ǎěǐǒǔǚǍĚǏǑǓǙ, and `` ` `` àèìòùǜÀÈÌÒÙǛ. The ü letters are U+01D6 U+01D8 U+01DA U+01DC and the Ü letters U+01D5 U+01D7 U+01D9 U+01DB, per CONTEXT D-03. The function that expands the table asserts 48 entries.

  The new test builds `MAPPINGS`, `ACCENTS` and the pinyin path in that order, in-process through the `run` fixture, to a tmp output. It asserts exit 0. The `run` fixture passes absolute paths, so the merge notes begin with the full pinyin path, not a bare `pinyin.yaml:`. The stderr assertion is that the output is exactly 16 lines, each starting with the pinyin path followed by `:`, each containing `merged duplicate` and `same as` followed by the accents path and `:`, and that no line contains `dropped`. It asserts the flattened dict equals the owner's expected sequences merged with the 44 accent entries and the 48 pinyin entries. It asserts 285 sequences and that exactly 32 pinyin sequences are absent from `accents_expected`. It pins `_<` ≤, `_>` ≥, `'e` é, `va` ǎ, `vE` Ě, `vv` ǚ, `vV` Ǚ and `` `o `` ò.
- **Verify:** `.venv/bin/pytest tests/test_mappings.py` passes, with `test_layered_build_with_accents` unchanged in `git diff`. Swapping one hand-written letter in the new table (ǚ for ǜ, say) makes the new test fail, and so does reversing the order of the accents and pinyin files on the command line, which turns the 16 notes around. Check both by hand and then revert.

  Testing scope:
  - Outcomes: AC1, AC2 and AC3. All 48 letters sit under lead and base, the total is 285, the 253 keep their values, and the 16 notes are merges with no drop.
  - Already covered: the two-file 253 pin and its empty stderr (`test_layered_build_with_accents`), and generator-equals-file (Task 1).
  - Added: one test and its hand-written table. Testing stops there, with no second three-file test and no per-letter parameterized cases.
  - Falsifiable: a wrong letter, a dropped or extra sequence, a `dropped` line, or a changed carried-over value fails the equality or the stderr assertion.

### Task 3: Type the pinyin leads through the key-event check

- **Files:** tests/test_key_events.py (`EXPECTED`, `SENTINEL`, `test_leads_fire_when_typed`, `type_sequences`)
- **Action:** Per D-06, build `MAPPINGS`, `ACCENTS`, the pinyin file and then the sentinel layer, in that order, so the 16 notes stay pinyin against accents and the sentinel stays the lowest layer. Replace the `(code, err) == (0, "")` pin with these assertions: the exit code is 0, stderr is exactly 16 lines, each with the pinyin path, `merged duplicate` and the accents path, and no line contains `dropped`. This replacement is the change D-06 and D-07 call superseded by design, not a regression. Add these 13 sequences to `EXPECTED` and keep the 15 Phase 5 ones as they are: `_a` ā, `va` ǎ, `vE` Ě, `vi` ǐ, `vv` ǚ, `vV` Ǚ, `_V` Ǖ, `'v` ǘ, `` `v `` ǜ, `` `V `` Ǜ, `` `i `` ì, `` `o `` ò and `_<` ≤. `va`, `vi` and `vv` are the machine form of roadmap SC3. Update the module docstring to cite phase 6 D-06 next to phase 5 D-03. Keep the sentinel `qz`: no lead in `pinyin.yaml` starts with `q`, so it stays prefix-free. Do not change `tests/key_probe.swift`. Its `shifted` set already holds `_`, and capitals such as `V` and `E` take shift through `isUppercase`, so it types every new sequence as it is (`.planning/phases/5/UAT.md`, phase 5: the probe typed the accent leads with `CFFIXED_USER_HOME` at a scratch dict).
- **Verify:** `.venv/bin/pytest tests/test_key_events.py` passes. Then the full gate, `.venv/bin/pytest --cov=src --cov-branch --cov-report=json` followed by `node .github/cadence/coverage-report-check.mjs --format python --report coverage.json`, passes with at least 85% lines and 85% branches over `src/` (AC7). As a falsifiability check by hand, dropping `pinyin.yaml` from the build call makes the test fail on stderr and on the new sequences; revert afterwards. `ls ~/Library/KeyBindings` before and after the run shows the same listing and modification times.

  Testing scope:
  - Outcomes: AC4. The `_` and `v` leads and the `v`/`V` bases fire when typed, `_<` still types ≤ with the `_` lead shared, the Phase 5 leads still fire, and the dict read is the scratch one.
  - Already covered: the probe harness, the scratch `CFFIXED_USER_HOME` and the sentinel (phase 5), and the full letter set at plutil level (Task 2).
  - Added: the 13 sequences and the stderr assertion, and nothing else. Typing all 48 letters is not added, because D-06 names the list.
  - Falsifiable: a lead that does not fire, a wrong layer order, or a build that reads the real home makes the typed values or the sentinel mismatch.

## Notes

- Plan shape follows the CONTEXT directive: one plan. All three tasks share the generated `pinyin.yaml`, and Tasks 2 and 3 depend on Task 1, so they are not independent slices.
- The 16 merge notes are the layering of `.planning/phases/1/CONTEXT.md` D-03 (phase 1): an identical entry in two lower layers is kept once and listed as a merged duplicate, which `tests/test_layers.py` already pins.
- The merge-note line numbers depend on the file layout chosen in Task 1. No test pins those line numbers, and AC5's byte-identity test pins the layout itself.
- `tests/test_mappings.py` `test_files_hold_no_private_use_character` covers `mappings.yaml` and `attic.yaml` only. No decision extends it to `pinyin.yaml`, so this plan does not either.
- AC6 is the optional TextEdit check (D-08), carried in "Must be true when done" with its human-verify tag. It has no task.
