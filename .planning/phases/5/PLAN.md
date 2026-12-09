---
phase: 5
plan: 1
requirements:
  - ACC-01
  - ACC-02
  - ACC-03
  - ACC-04
files:
  - src/compose_build/emit.py
  - src/compose_build/accents.py
  - accents.yaml
  - mappings.yaml
  - tests/test_emit.py
  - tests/test_mappings.py
  - tests/test_accents.py
  - tests/conftest.py
  - tests/key_probe.swift
  - tests/test_key_events.py
---

# Phase 5: European accents - Plan 1: Accents as a mark lead then the letter

## Goal

Spanish, German and French letters are a mark lead then the letter, generated from Unicode data.

## Must be true when done

- `python -m compose_build mappings.yaml accents.yaml` exits 0 and prints nothing to stderr. In the built dict, with the key escapes removed, each of the 42 letters sits under its lead and base, lower case and capital (`'e` é, `` `a `` à, `"u` ü, `"Y` Ÿ, `,c` ç, `^o` ô, `~n` ñ). `??` inserts ¿ and `!!` inserts ¡.
- That dict holds exactly 253 sequences: the 209 of `mappings.yaml`, which is Phase 4's 211 less `~n` and `~N`, plus the 44 of `accents.yaml`. Every carried-over sequence keeps its value, including `ss` ß, `SS` ẞ, `ae` æ, `AE` Æ, `oe` œ and `OE` Œ.
- In the built dict file, every `^`, `~`, `$`, `@`, `#` and `\` in a key, at any level, has a backslash before it. plutil's JSON shows `\^` and `\~` under `§` and `\~` under `n`, and no key is a bare `^` or `~`.
- The test suite runs a key-event check against the built dict in a scratch home named by `CFFIXED_USER_HOME`. Typing `§` and then `'e`, `"U`, `,c`, `^o`, `~n`, `` `a ``, `^O`, `~N`, `??`, `!!`, `^2`, `~=`, `=~`, `n~` and `*l` gives é Ü ç ô ñ à Ô Ñ ¿ ¡ ² ≈ ≈ ñ λ. A sentinel sequence that only the scratch dict holds types its value, and nothing under `~/Library/KeyBindings` is read or written.
- Running `python -m compose_build.accents` again leaves `accents.yaml` byte-identical, and a test asserts that the generator's output equals the committed file.
- The test suite passes with at least 85% line and 85% branch coverage over `src/`.
- (human-verify: needs the owner typing in a restarted TextEdit) After `python -m compose_build.install mappings.yaml accents.yaml` and a restart of TextEdit, typing `§'e`, `§"U`, `§,c`, `§^o` and `§~n` gives é, Ü, ç, ô and ñ. This check is optional by the owner's decision of 2026-12-08 on Phase 3 AC5, carried forward in CONTEXT D-09. /cad-verify records it `skipped` with that decision as the reason and does not ask again.

## Context

- D-01: the emitter backslash-escapes every key character in `^ ~ $ @ # \`, at every level of the tree, and never in values. D-02: `accents.yaml` is generated, committed and loaded as a lower layer. D-03: leads are proven by typing through a Swift AppKit probe in the suite. D-04 and D-05 fix the 44 entries and the NFC rule. D-06 moves `~n` and `~N` out of `mappings.yaml`. D-08 lists the pins that change on purpose.
- Owner file pins live in `tests/test_mappings.py` (`built`, `flatten`, `sequences`, `expected_from_baseline`, `test_built_dict_is_the_baseline_less_what_left`). Emitter pins live in `tests/test_emit.py` (`test_special_characters_round_trip`). `tests/conftest.py` holds the `run`, `write_yaml` and `plutil_json` helpers.
- Out of scope: any change to `reader.py`, `conflicts.py`, `__main__.py`, `install.py`, `restore.py`, `live.py`, `attic.yaml` or `.github/workflows/test.yml`. Also out: pinyin and the macron and caron leads (Phase 6), and any letter beyond D-04.

## Tasks

### Task 1: Escape modifier characters in dict keys

- **Files:** src/compose_build/emit.py (`_quote`, `_render`), tests/test_emit.py (`MAPPINGS`, `test_special_characters_round_trip`), tests/test_mappings.py (`flatten`)
- **Action:** Per CONTEXT D-01, make the emitter write every key character in `^`, `~`, `$`, `@`, `#` and `\` with one backslash before it, at every level of the tree, so the key string `\^` appears in the file as `"\\^"`. Apply the escape to keys only. `_quote` currently serves both keys and values, and a value such as `back\slash` or `~` must keep coming out exactly as it does today. Use only the backslash form. CONTEXT D-01 records that octal and hex forms are refused at load and that `$^` does not fire. Add a short comment or docstring at the escape that records three facts: the rule is undocumented, it was proven by experiment on Darwin 27.0.0, and an unescaped `^` or `~` is read as a modifier flag. Do not change `build_tree`. The tree keeps the characters as typed, and only the rendering changes.

  In `tests/test_emit.py`, update the pins that D-08 supersedes. `tree["^"]` becomes `tree["\\^"]` and `tree["~"]` becomes `tree["\\~"]`. The backslash key under `k` becomes the two-character key `\\`, written `"\\\\"` as a Python literal. Extend `MAPPINGS` with one entry per remaining escaped character, `$`, `@` and `#`, plus one entry with an escaped character past the first level, such as `n~`. Quote the keys YAML needs quoted (`"@…"`, `"#…"`), and pin each one's escaped key in the plutil JSON. Today's fixture exercises only `^`, `~` and `\`, so the new entries are what catch a partial escape set or a lead-only escape.

  In `tests/test_mappings.py`, make `flatten` undo the escape before it joins a key into a sequence. A key that is a backslash followed by one of the six characters becomes that character. The `\\` key must become a single `\`, never an empty string. Without this step the existing 211-sequence equality turns red, because `^1`, `^2`, `~=`, `=~`, `~n`, `~N`, `n~` and `N~` come back escaped. Keep that equality unchanged in this task, as proof that the escape loses and changes no sequence.
- **Verify:** `.venv/bin/pytest` passes. Then `.venv/bin/python -m compose_build mappings.yaml -o <scratch>/d.dict` exits 0 with empty stderr, and `plutil -convert json -o - <scratch>/d.dict` shows the keys `\^` and `\~` under `§`, `\~` under `n`, `N` and `=`, and no bare `^` or `~` key. This is the exit-0, empty-stderr and plutil inspection method of phases/4/UAT.md (phase 4).

  Testing scope:
  - Outcomes: D-01's escape at every level and for every one of the six characters, with values untouched.
  - Already covered: values with `\` (`v4` in `test_emit.py`) and the `~` value (`t: ~` in `tests/test_malformed.py`) guard the values-only side. The 211 equality guards against any sequence being lost or changed.
  - Added: the updated and extended pins in `test_special_characters_round_trip`, and nothing else.
  - Falsifiable: escaping only the first level, skipping `#`, or escaping values makes the suite fail.

### Task 2: Prove the escaped leads fire with an AppKit key-event probe

- **Files:** tests/key_probe.swift, tests/conftest.py, tests/test_key_events.py
- **Action:** Build the key-event check of CONTEXT D-03 with the D-01 method, first against the owner's file alone. This is the tracer for the whole phase: it is the one piece rebuilt from prose on an undocumented mechanism, so it lands right after the escape. No source of the planning experiment was kept in the repo, so the method is restated here in full.

  `tests/key_probe.swift` is a Swift program that does the following.
  - It creates an `NSWindow` holding an `NSTextView` as first responder.
  - For each sequence it is given, it feeds the text view `NSEvent` key-down events, one per character, typing `§` first. Each event carries the character, with key code 0, and shifted characters carry the `.shift` flag: capitals and shifted punctuation such as `"`, `?`, `!`, `^`, `~` and `*` (D-01). Setting the same character as the characters-ignoring-modifiers value is the planner's choice, since D-01 does not record it. The executor may change it if the probe needs to.
  - The events must go through the text view's normal key handling, so that `NSKeyBindingManager` interprets them against the user dict.
  - It reports the text each sequence inserted, in input order, in a form the test parses unambiguously as UTF-8. One sequence's leftover state must not affect the next. Clear or replace the text view between sequences, and make sure a dead sequence cannot change the following results.
  - It runs unattended, with no user interaction.

  The probe reads the dict at `Library/KeyBindings/DefaultKeyBinding.dict` under the folder named by `CFFIXED_USER_HOME`. CONTEXT D-01 found that `HOME` is ignored, so without that variable the probe reads the live dict.

  In `tests/conftest.py`, add a session-scoped fixture that compiles the probe once per test session with `swiftc` into a pytest session temporary folder. This is the planner's choice of how it is compiled and cached (D-03 leaves it open). No build product lands in the repo, so `.gitignore` is untouched, and Phase 6 reuses the fixture. If `swiftc` is not on `PATH`, or the compile fails, the fixture FAILS with a clear message and never skips. D-03 says the check does not pass by skipping on this Mac. Give the compile a timeout.

  In `tests/test_key_events.py`, take these steps.
  - Write a sentinel mapping file into `tmp_path` holding one entry. Its sequence is made only of unshifted characters outside the six escaped ones, so a broken escape cannot also break the sentinel. Its sequence and value appear in neither `mappings.yaml` nor `accents.yaml`, and it must conflict with neither.
  - Build `mappings.yaml` and then the sentinel file as a lower layer with the existing `run` fixture. Output goes to `<tmp_path>/home/Library/KeyBindings/DefaultKeyBinding.dict`. Assert exit 0 and empty stderr.
  - Run the compiled probe in a subprocess with a timeout. Its environment is the current environment with `CFFIXED_USER_HOME` set to `<tmp_path>/home`.
  - Assert that the five AC4 sequences the owner's file already holds, `^2`, `~=`, `=~`, `n~` and `*l`, give exactly ² ≈ ≈ ñ λ. Assert also that the sentinel gives its value. Leave out `~n` and `~N`: Task 4 removes them from the owner's file, and Task 6 adds them back through `accents.yaml`.

  The sentinel firing is the proof that the scratch dict, not the live one, was read (D-03). Neither the build nor the probe writes outside `tmp_path`, and the `-o` path is under `tmp_path`, so nothing under `~/Library/KeyBindings` is read or written. Add no other check beside the sentinel, such as a watch on the live folder's timestamps: D-03 names the sentinel as the proof.
- **Verify:** `.venv/bin/pytest tests/test_key_events.py -v` passes on this Mac, with the test reported as passed, not skipped. As a falsification check, temporarily revert Task 1's key escape in `src/compose_build/emit.py`. The test should then fail on `^2`, `~=`, `=~` and `n~` while the sentinel still passes, matching the owner's Phase 3 result that `§^2` gives `^2`. Restore the escape after the check, and do not commit the revert. `.venv/bin/pytest` passes in full.

  Testing scope:
  - Outcomes: D-03's mechanism, which is the scratch dict read, the sentinel firing, and the escaped leads firing by typing.
  - Already covered: the plutil-level escape (Task 1). D-03 records that this does not prove a lead fires.
  - Added: one key-event test.
  - Sufficient evidence: the test passes, and it fails with the escape reverted. Stop there.

### Task 3: Generate accents.yaml from Unicode data

- **Files:** src/compose_build/accents.py, accents.yaml, tests/test_accents.py
- **Action:** Create the generator that runs as `python -m compose_build.accents` and writes `accents.yaml` at the repo root, which is the parent of `src/` as `__main__.REPO_ROOT` computes it. It does this wherever the command is run from (CONTEXT D-02). It generates exactly the 44 entries of D-04:
  - acute `'` (U+0301) on a e i o u
  - grave `` ` `` (U+0300) on a e u
  - circumflex `^` (U+0302) on a e i o u
  - diaeresis `"` (U+0308) on a e i o u y
  - tilde `~` (U+0303) on n
  - cedilla `,` (U+0327) on c
  - each capital with the capital base
  - `??` ¿ (U+00BF) and `!!` ¡ (U+00A1)

  Each letter is `unicodedata.normalize("NFC", base + mark)` (D-05). The generator refuses any pair that does not compose to one code point. It exits non-zero with a message naming the pair, and it leaves the existing `accents.yaml` untouched. Write the 42 letters nowhere as literals in the generator, because the roadmap goal is "generated from Unicode data". `¿` and `¡` are the exception: they are punctuation with no composition and are stated by code point.

  The output format is the planner's choice, recorded here as CONTEXT's flagged assumptions allow.
  - The file opens with a header comment with three points: the file is generated by `python -m compose_build.accents` and is not to be edited by hand, it is a lower layer built as `python -m compose_build mappings.yaml accents.yaml`, and the owner's `mappings.yaml` wins any conflict.
  - Entries come in lead order: acute, grave, circumflex, diaeresis, tilde, cedilla. Within each lead, the lower-case bases come in the order above, then the same bases as capitals. `??` and `!!` come last.
  - One entry per line, with the letter as a literal character value.
  - Every key is quoted (D-02, Phase 4 D-03). Use double quotes, except the diaeresis keys, which contain `"` and so are single-quoted (`'"u'`).
  - Write UTF-8 with `\n` line endings, so the bytes do not depend on the platform.

  Structure the module so a test can do four things: get the generated text without writing the repo file, call the composition step on an arbitrary base and mark, run the writing entry point against a temporary folder, and reach the entry point's refusal path. The letter table is fixed, so a test can reach the refusal only if the table, or the composition step it uses, can be substituted from the test. Otherwise "nothing is written" cannot be asserted and the branch stays uncovered. Then run the generator once and commit the `accents.yaml` it writes.

  In `tests/test_accents.py`, test four things.
  - AC5: the generated text equals the committed `accents.yaml` bytes. The test must compare without letting the generator write the repo file first, or it could never fail.
  - `compose_build.reader.read_file` reads the committed file with no problems and returns exactly 44 entries.
  - The refusal: `q` plus U+0327 stays two code points, as a planning probe on 2026-12-08 showed. Drive the entry point with that pair, against a temporary folder that already holds an `accents.yaml`. Assert a non-zero exit or raised refusal naming the pair, and assert that the existing file is unchanged.
  - The entry point writes byte-identical output into a temporary folder, never into the repo's own `accents.yaml`.
- **Verify:** Run `.venv/bin/python -m compose_build.accents`, copy `accents.yaml` to `<scratch>/first.yaml`, run the generator again, and `cmp <scratch>/first.yaml accents.yaml` exits 0 (AC5). `.venv/bin/pytest tests/test_accents.py` passes. `.venv/bin/pytest --cov=src --cov-branch --cov-report=term-missing tests/test_accents.py` shows the refusal branch and the writing path of `src/compose_build/accents.py` covered.

  Testing scope:
  - Outcomes: AC5, plus a generated file that reads clean with 44 entries.
  - Already covered: nothing, because the module is new.
  - Added: the four tests above. Do not add a per-letter check of values here. Task 5 checks every letter against an independent literal table in the built dict, which is where AC1 is observed.
  - Stop there.

### Task 4: Move `~n` and `~N` out of the owner's file

- **Files:** mappings.yaml (`# letters with diacritics` section), tests/test_mappings.py (`test_built_dict_is_the_baseline_less_what_left`)
- **Action:** Per CONTEXT D-06, delete the `~N: Ñ` and `~n: ñ` lines from `mappings.yaml`. Keep `N~: Ñ` and `n~: ñ`, which D-01 now makes typable (D-07). Touch nothing else in the file. `accents.yaml` supplies `~n` and `~N` with the same values. If they stayed in the owner's file, `resolve_layers` in `src/compose_build/conflicts.py` would drop the accent entries with a note on stderr even though the values are equal. That is Phase 1 D-03 behavior (phases/1/CONTEXT.md, phase 1) and fails roadmap SC2.

  In `tests/test_mappings.py`, move the owner-file pin to 209 as D-08 states. In `test_built_dict_is_the_baseline_less_what_left`, remove `~n` and `~N` from the expected set, keep `n~` and `N~`, and change the count from 211 to 209. Keep the `len(expected) == 185` baseline step and the eight literal Greek pins as they are.
- **Verify:** `.venv/bin/python -m compose_build mappings.yaml -o <scratch>/d.dict` exits 0 with empty stderr. `.venv/bin/pytest tests/test_mappings.py tests/test_key_events.py` passes, with the 209 equality and the Task 2 typing check still green, since `n~` stays.

  Testing scope:
  - Outcomes: the D-06 removal and the D-08 count.
  - Already covered: the `built` fixture's exit-code and empty-stderr check.
  - Added: only the moved pin.
  - Falsifiable: leaving either line in `mappings.yaml` breaks the 209 equality.

### Task 5: Pin the layered build of mappings.yaml and accents.yaml

- **Files:** tests/test_mappings.py (`built`, `flatten`, `expected_from_baseline`, new layered-build test)
- **Action:** Add a test in `tests/test_mappings.py` that builds `mappings.yaml` then `accents.yaml` as a lower layer into a temporary path, through the existing `run` fixture. It asserts the following.
  - Exit 0 and stderr exactly empty. This is roadmap SC2 and AC1: no accent entry is dropped or merged. It is also what catches a missed D-06, because a planning probe showed the count is 253 either way.
  - The unescaped sequences equal the Task 4 209-sequence expectation plus the 44 accent entries, exactly 253 (AC2). Build the 209 part the same way `test_built_dict_is_the_baseline_less_what_left` does, sharing a helper rather than copying it if that is cleaner.
  - The 44 expected accent entries come from a literal table written in the test, one row per lead: lead, bases, and the letters as typed literals. For example, acute on `aeiouAEIOU` gives `áéíóúÁÉÍÓÚ`, and diaeresis on `aeiouyAEIOUY` gives `äëïöüÿÄËÏÖÜŸ`. `??` → U+00BF and `!!` → U+00A1 are written by code point. Never derive these from `accents.yaml` or from `unicodedata`, because then the test passes whatever the generator writes.
  - Literal pins for AC1's examples and AC2's carried-over values: `'e` é, `` `a `` à, `"u` ü, `"Y` Ÿ, `,c` ç, `^o` ô, `~n` ñ, `ss` ß, `SS` ẞ, `ae` æ, `AE` Æ, `oe` œ, `OE` Œ.
  - AC3, on the RAW plutil JSON before any unescaping: the keys `\^` and `\~` exist under `§`, `\~` exists under `n`, and a walk of every level finds no key that is a bare `^`, `~`, `$`, `@`, `#` or `\`.
- **Verify:** `.venv/bin/pytest tests/test_mappings.py` passes. Also, `.venv/bin/python -m compose_build mappings.yaml accents.yaml -o <scratch>/d.dict` exits 0 with empty stderr.

  Testing scope:
  - Outcomes: AC1, AC2 and AC3 on the real files.
  - Already covered: the owner-only 209 pin (Task 4) and the escape mechanics on a fixture (Task 1).
  - Added: this one layered test.
  - Falsifiable: a wrong letter in the generator, a dropped accent entry, or an unescaped lead makes it fail.
  - Stop there. Add no per-letter parametrization, because the full-dict equality already fails on any single letter.

### Task 6: Type the accent leads through the key-event probe

- **Files:** tests/test_key_events.py
- **Action:** Extend the Task 2 check to AC4 in full. The scratch build becomes `mappings.yaml`, then `accents.yaml`, then the sentinel file, still asserting exit 0 and empty stderr. The typed list becomes exactly AC4's 15 sequences: `'e`, `"U`, `,c`, `^o`, `~n`, `` `a ``, `^O`, `~N`, `??`, `!!`, `^2`, `~=`, `=~`, `n~`, `*l`. They must give exactly é Ü ç ô ñ à Ô Ñ ¿ ¡ ² ≈ ≈ ñ λ, one per sequence, and the sentinel must still give its value. Keep the Task 2 fixture, the `CFFIXED_USER_HOME` scratch home and the sentinel as they are. Add no sequence beyond AC4's list.
- **Verify:** `.venv/bin/pytest tests/test_key_events.py -v` passes on this Mac and is reported as passed, not skipped.

  Then run the full suite with the project's coverage commands. `.venv/bin/pytest --cov=src --cov-branch --cov-report=json` passes, and `node .github/cadence/coverage-report-check.mjs --format python --report coverage.json` exits 0 with lines and branches at 85% or more (AC7). The required CI job `test` runs the same two commands on `macos-latest`.

  Testing scope:
  - Outcomes: AC4, and AC7 for the whole phase.
  - Already covered: the mechanism and its falsification (Task 2), and the plutil-level values (Task 5).
  - Added: the extended sequence list in the one key-event test.
  - Stop there. If coverage falls short, measure it, report the gap, and close it with meaningful tests of `src/compose_build/accents.py` or `emit.py`.

## Notes

- Plan shape: one plan, as CONTEXT directs. All six tasks are sequential in one file. Tasks 1, 4 and 5 all touch `tests/test_mappings.py`, and Tasks 2 and 6 both touch `tests/test_key_events.py`, so no split is possible.
- Order: the escape lands first, so the existing 211 pin proves it is lossless. The key-event probe follows straight away as the end-to-end tracer. It proves that escaped leads fire by typing, through the owner's own `^2`, `~=`, `=~` and `n~`, before any accent data exists. Next the generator writes `accents.yaml`, `~n` and `~N` leave the owner's file, the layered build is pinned at plutil level, and finally the probe types the full AC4 list. Each commit leaves the suite green.
- AC6 has no task, because it writes no file. It appears in "Must be true" with its human-verify tag, and it is optional only by the owner's decision carried in CONTEXT D-09.
- From CONTEXT D-03 (phase 5): a plutil-level pin did not prove a lead fires. `tests/test_emit.py` pinned `tree["^"]["2"]` while `§^2` was dead, which is why the typing check stands apart from Task 5's plutil pins. The conflict rules of phases/1/CONTEXT.md D-03 (phase 1) are why Task 4 removes `~n` and `~N` rather than relying on a merge: a lower entry that matches an owner entry is dropped, never merged.
- Assumption carried from CONTEXT: the probe's synthetic events behave like real key presses, and the escape holds in TextEdit as it does in the probe. If AC6 fails while AC4 passes, ACC-04 reopens as the owner's choice of other leads.
- Not proven at planning time: whether the AppKit probe runs on a GitHub `macos-latest` runner, which needs `swiftc` and a session that can create an `NSWindow`. CONTEXT records that no code host is configured and that the suite runs locally, so this Mac is where the check must pass. If a runner cannot run the probe, the fixture fails rather than skips.
