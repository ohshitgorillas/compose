---
phase: 2
plan: 1
requirements:
  - MAP-01
  - MAP-02
  - MAP-03
  - MAP-04
files:
  - mappings.yaml
  - attic.yaml
  - src/compose_build/reader.py
  - tests/test_mappings.py
  - tests/test_malformed.py
---

# Phase 2: Clean the owner's mappings - Plan 1: Clean the owner's mappings

## Goal

The owner's own file builds cleanly, with no blank characters or dead sequences, and keeps every emoji except the ones that clash with another sequence.

## Must be true when done

- Running `.venv/bin/python -m compose_build mappings.yaml` exits 0, prints nothing to stderr, and writes `build/DefaultKeyBinding.dict`, which `plutil -lint` accepts.
- In the built dict `times` inserts × (U+00D7), `~=` and `=~` insert ≈ (U+2248), `/=` and `=/` insert ≠ (U+2260), and `SS` inserts ẞ (U+1E9E). No value in `mappings.yaml` or `attic.yaml` contains a code point in U+E000–U+F8FF.
- Building a file whose value contains U+E000, or any code point in U+F0000–U+FFFFD or U+100000–U+10FFFD, exits non-zero, leaves no file at the output path, and the report names the file and line.
- The built dict maps `No` to №, `00` to ‰ and `03` to ↉.
- The built dict has none of `bee`, `beer`, `rain`, `rainbow`, `sun`, `sunflower`, `win`, `wine`, `ssh`, `octo`, `orange`, `mushroom` and `chili`. Each one sits in `attic.yaml` with its baseline key and value, and `ss`, `oc`, `or`, `mu` and `chi` insert ß, ©, ®, μ and χ.
- Every other baseline entry (commit 27ab56b) is in the built dict with its baseline value, the other 76 emoji included, and so are the six repaired values. That is 185 sequences. Only `upsilon` and the 13 attic entries are missing.
- The test suite passes with at least 85% line and 85% branch coverage over `src/`.

## Context

- Locked decisions D-01 to D-06 in `.planning/phases/2/CONTEXT.md`. The baseline is `tests/fixtures/mappings-27ab56b.yaml`, byte-identical to `mappings.yaml` at 27ab56b. Never edit it: Phase 1's `test_baseline_mappings_are_refused` depends on it.
- `src/compose_build/reader.py` `read_file` is where malformed input becomes a `path:line:` problem. `src/compose_build/__main__.py` `main` refuses the build on any reader problem from any file and removes the output, so the private-use check needs no change outside the reader.
- Test helpers already exist. `tests/conftest.py` has the `run` and `write_yaml` fixtures, `plutil_json` and `plutil_lint`. `tests/test_malformed.py` has `refused`, which asserts exit 1, no output and no traceback.
- Out of scope: writing to `~/Library/KeyBindings/`, install and restore, Greek by lead, retiring the other spelled-out names, `Sigma` → `sum`, the accent and pinyin layers, and any change to the 76 emoji that stay.

## Tasks

### Task 1: Delete the entries that leave the owner's file for good

- **Files:** mappings.yaml
- **Action:** Remove the second `chi: χ` entry, the one in the `# greek` block after `iota` (D-05). Keep the first `chi`, after `psi`. Remove `upsilon: υ` (D-05). `up` (↑) already hides it, and υ returns in Phase 4. Remove the commented `#joy: :joy:` and `#sob: :sob:` lines at the top of the file (D-04). D-04 names only those two lines, so the `# emoji` heading on line 1 stays. Leave every other line byte-for-byte as it is, `mu`, `chi`, `Sigma` and the other Greek names included, because they stay until Phase 4.
- **Verify:**
  - Run `.venv/bin/python -m compose_build mappings.yaml` and check that it exits 1.
  - Check that stderr lists exactly 9 problems, all shadows: `mu`→`mushroom`, `chi`→`chili` (reported once, from the remaining `chi`), `ss`→`ssh`, `oc`→`octo`, `or`→`orange`, `sun`→`sunflower`, `rain`→`rainbow`, `win`→`wine` and `bee`→`beer`.
  - Check that stderr contains no `duplicate` and no `upsilon`.
  - Check that `grep -c '^chi:' mappings.yaml` prints 1 and that `grep -nE 'joy|sob|upsilon' mappings.yaml` shows only the `sob: 😭` emoji line.
  - Testing scope: no new test in this task. The file cannot build yet, and Task 5's baseline comparison pins exactly which entries are gone. Run `.venv/bin/pytest`; it still passes, because no existing test reads the live file.

### Task 2: Move the 13 clashing emoji to attic.yaml

- **Files:** mappings.yaml, attic.yaml, tests/test_mappings.py
- **Action:**
  - **The move:** create `attic.yaml` at the repo root and move the 13 emoji entries of D-04 into it: `bee`, `beer`, `rain`, `rainbow`, `sun`, `sunflower`, `win`, `wine`, `ssh`, `octo`, `orange`, `mushroom` and `chili`. Move each line as it is written, not retyped. Values such as ☀, ✌ and 🌶 may carry variation selectors, and the owner must be able to paste any line back unchanged (D-01).
  - **The attic file:** use the same YAML format as `mappings.yaml` (D-01). Keep the entries in their baseline file order. Open the file with one comment line saying that no build loads it and that entries can be copied back into `mappings.yaml`. The file keeps its own internal pairs (`bee`/`beer` and the others), which is harmless because it is never built.
  - **What stays:** delete the 13 lines from `mappings.yaml` and touch nothing else there, so the other 76 emoji keep their lines and values.
  - **No command names the attic:** no build command, CI step, default or code path may name `attic.yaml` (D-01). The CLI builds only the files given on its command line.
  - **The test module:** create `tests/test_mappings.py` to pin the real file. Point it at the repo root's `mappings.yaml` and `attic.yaml` through the test file's own location, as `tests/test_owner_conflicts.py` does for its fixture.
    - Build `mappings.yaml` with the `run` fixture and `-o` under `tmp_path`, so tests never write into the repo's `build/`.
    - Assert exit 0, empty stderr and a `plutil_lint` OK (AC1).
    - Assert that none of the 13 sequences is in the built dict, and that `ss`, `oc`, `or`, `mu` and `chi` insert ß, ©, ®, μ and χ (AC5).
    - Read `attic.yaml` through `compose_build.reader.read_file`, never through the CLI (D-01). Assert that it reports no problems and that its (sequence, value) pairs are exactly the 13 pairs `read_file` gives for those keys from `tests/fixtures/mappings-27ab56b.yaml` (AC5).
- **Verify:**
  - Run `.venv/bin/python -m compose_build mappings.yaml` and check that it exits 0 with empty stderr.
  - Check that `plutil -lint build/DefaultKeyBinding.dict` prints OK.
  - Check that `grep -rn attic src .github pyproject.toml` prints nothing.
  - Check that `.venv/bin/pytest tests/test_mappings.py` passes.
  - Testing scope: the observable outcomes are the real file building clean, the 13 being absent with the five short sequences live, and the attic matching the baseline byte for byte. The tests above settle all three against the fixture, which is an independent expectation. The attic's internal pairs need no test, because building it is never supported. Testing stops there.

### Task 3: Give the six blank values their real characters

- **Files:** mappings.yaml, tests/test_mappings.py
- **Action:**
  - **The six values (D-03):** replace the private-use values. `times` gets × (U+00D7), `~=` and `=~` get ≈ (U+2248), `/=` and `=/` get ≠ (U+2260), and `SS` gets ẞ (U+1E9E).
  - **How they are written (planner's choice under CONTEXT's flagged assumption):** write them as literal characters, not YAML escapes. Every other value in the file is a literal character, and the owner reads the file by eye. Keep the existing trailing comments (`# multiply symbol`, `# approx equals`, `# not equal to`), and keep at least one space between each value and its `#`, so YAML still reads the `#` as a comment.
  - **Tests:** extend `tests/test_mappings.py`.
    - Assert that the built dict maps each of the six sequences to its character, comparing by code point (AC2).
    - Assert that the decoded UTF-8 text of `mappings.yaml` and of `attic.yaml` contains no code point in U+E000–U+F8FF (AC2). Scan the raw text, not the values `read_file` returns. Once Task 4 lands, `read_file` moves a private-use value out of its entries, so a scan of entries could never fail. The raw-text scan stays an independent check on the files themselves, apart from Task 4's build-time refusal.
- **Verify:**
  - Check that `.venv/bin/python -c "import sys; t=open('mappings.yaml',encoding='utf-8').read()+open('attic.yaml',encoding='utf-8').read(); sys.exit(any(0xE000<=ord(c)<=0xF8FF for c in t))"` exits 0.
  - Build with `.venv/bin/python -m compose_build mappings.yaml`. Check that `plutil -convert json -o - build/DefaultKeyBinding.dict` shows `times` as `×`, `~=`/`=~` as `≈`, `/=`/`=/` as `≠` and `SS` as `ẞ`, or as those characters.
  - Check that `.venv/bin/pytest tests/test_mappings.py` passes.
  - Testing scope: one assertion per repaired sequence plus the file scan is the whole check. The values are fixed data, so there is no other behavior to cover.

### Task 4: Refuse values that contain a private-use character

- **Files:** src/compose_build/reader.py, tests/test_malformed.py
- **Action:**
  - **The rule (D-02):** in `read_file` (`src/compose_build/reader.py`), report a value containing any code point in U+E000–U+F8FF, U+F0000–U+FFFFD or U+100000–U+10FFFD as malformed input. The report is one problem in the reader's existing form: it starts with `path:line:`, names the key the way the other value problems do, says the value holds a private-use character, and gives the code point as `U+` and hex digits.
  - **Values only:** apply the check to values, not keys. `_not_text` runs on both keys and values, so either keep the check out of it or call it only on the value. D-02 locks a rule on values, and widening it to keys would be a second rule nobody decided.
  - **Refusal:** let the reader problem refuse the build as every other reader problem does. `main` in `src/compose_build/__main__.py` already refuses the build and removes the output for a reader problem in any file, so that file needs no change.
  - **Tests:** add a parametrized test to `tests/test_malformed.py` using the existing `refused` helper, which already asserts exit 1, no output and no traceback. Use one value per range written as a YAML double-quoted escape: U+E000 (AC3), U+F8FF, U+F0000 and U+10FFFD. Assert that the report contains `path:line:` for the right line and the private-use wording.
- **Verify:**
  - Check that `.venv/bin/pytest tests/test_malformed.py tests/test_mappings.py tests/test_owner_conflicts.py` passes. `test_mappings.py` still building clean shows that the check does not catch emoji or the repaired values. `test_baseline_mappings_are_refused` still passes, because the six private-use keys are in no duplicate or shadow pair.
  - Run `.venv/bin/python -m compose_build tests/fixtures/mappings-27ab56b.yaml -o build/baseline.dict` (`build/` is gitignored). Check that it exits 1 and that stderr names lines 66, 71, 72, 73, 74 and 123 as private-use problems, alongside the 13 conflict problems.
  - Testing scope: the outcome is refusal with file and line for each locked range. One code point per range catches a check limited to the BMP or with a wrong bound. False positives are covered by the real-file build in `tests/test_mappings.py`. A key test is out of scope, because D-02 locks a rule on values only. A lower-file test adds nothing, because `main` already treats every file's reader problems alike (`test_malformed_lower_file_refuses_the_build`). Testing stops there.

### Task 5: Pin the built dict against the baseline

- **Files:** tests/test_mappings.py
- **Action:**
  - **Expected entries:** extend `tests/test_mappings.py`. Flatten the built dict's tree from `plutil_json` into a sequence → value mapping, and compare it for exact equality with an expectation built from `tests/fixtures/mappings-27ab56b.yaml`, never from the live file.
    - Start from the baseline's entries.
    - Drop `upsilon` and the 13 attic keys.
    - Set the six D-03 keys to their new values.
    - Count the two baseline `chi` entries once, since both insert χ.
  - **Parsing the baseline:** after Task 4, `read_file` on the fixture reports the six private-use values as problems and leaves them out of its entries. The test must therefore add those six keys explicitly, not rely on `read_file` returning them.
  - **Count:** assert that the expectation has exactly 185 sequences (200 baseline entries minus the duplicate `chi`, `upsilon` and the 13), so a broken expectation cannot pass by matching a broken build (AC6).
  - **The three typed keys:** assert explicitly that `No` inserts №, `00` inserts ‰ and `03` inserts ↉ (AC4, D-06). No file change is needed for them.
- **Verify:**
  - Check that `.venv/bin/pytest --cov=src --cov-branch --cov-report=json` passes in full.
  - Check that `node .github/cadence/coverage-report-check.mjs --format python --report coverage.json` exits 0, with line and branch coverage at or above 85% (AC7).
  - Testing scope: the exact-equality comparison with the fixture is the one check that covers AC6, AC4 and the absence half of AC5. It catches a dropped, altered or added entry that the targeted assertions would miss. Once it and the coverage gate pass, testing is complete.

## Notes

- **Plan shape:** this is one plan, as CONTEXT directs. Every task touches `mappings.yaml` or `tests/test_mappings.py`, so the tasks could not be split into independent plans anyway.
- **Task order:** the data edits come before the private-use check. The real-file test starts in Task 2, the first point at which the file builds, and the suite stays green after every task. If the check came first, Task 2's build would still fail on the six blank values.
- **Baseline in CI:** the test expectations come from `tests/fixtures/mappings-27ab56b.yaml`, not `git show 27ab56b`, because CI's `actions/checkout@v4` makes a shallow clone.
- **Keys read as typed:** that `No`, `00` and `03` stay text is Phase 1 behavior (`.planning/phases/1/UAT.md`, phase 1). Task 5 only pins it on the real file.
- **A stale flag in CONTEXT:** CONTEXT flags `.planning/ROADMAP.md` SC4 and `.planning/PROJECT.md` Key Decisions as stale. Both already name the 13 clashing emoji (commit c210416), so no correction is needed.
