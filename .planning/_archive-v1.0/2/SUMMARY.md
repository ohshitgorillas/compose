---
phase: 2
status: complete
completed: 2026-12-08
---

# Phase 2: Clean the owner's mappings - Summary

The owner's `mappings.yaml` now builds with exit 0 and an empty stderr. The six blank values hold real characters, the dead and duplicate lines are gone, and the 13 clashing emoji sit in an unloaded `attic.yaml`. The reader now refuses any value that contains a private-use character.

## What shipped

- Dead lines removed (the duplicate `chi`, `upsilon`, and the commented-out emoji lines) - `mappings.yaml`
- The 13 clashing emoji (`bee`, `beer`, `rain`, `rainbow`, `sun`, `sunflower`, `win`, `wine`, `ssh`, `octo`, `orange`, `mushroom`, `chili`) moved verbatim to an attic file that nothing loads - `attic.yaml`
- `times`, `~=`, `=~`, `/=`, `=/` and `SS` now insert ×, ≈, ≈, ≠, ≠ and ẞ - `mappings.yaml`
- A value holding a private-use code point (U+E000–U+F8FF and the two supplementary private-use planes) is refused with a `path:line:` report - `src/compose_build/reader.py`
- The built dict is pinned to exactly 185 sequences derived from the 27ab56b baseline, with No/00/03 pinned too - `tests/test_mappings.py`, `tests/test_malformed.py`

## Commits

| Plan | Task | Commit | Description |
|---|---|---|---|
| 1 | 1 | 10070c4 | Drop the duplicate chi, upsilon and the commented emoji lines |
| 1 | 2 | 1d920de | Move the 13 clashing emoji to an unloaded attic.yaml |
| 1 | 3 | f337124 | Give times, ~=, =~, /=, =/ and SS real characters |
| 1 | 4 | 2c3bd07 | Refuse values holding a private-use character |
| 1 | 5 | bf19f8c | Pin the built dict against the 27ab56b baseline |

## Deviations

None - plans executed as written.

## Open items

None.

## Goal check

The five commits deliver the goal. Running `.venv/bin/python -m compose_build mappings.yaml` exits 0 with 0 bytes on stderr, and `plutil -lint build/DefaultKeyBinding.dict` reports OK (checked directly). The blank characters are fixed (f337124) and are now refused at read time (2c3bd07). The plan-1 report records that the baseline fixture build fails on lines 66, 71-74 and 123 and writes no output file. The dead sequences are removed (10070c4). The emoji are kept except the 13 clashing ones, which went to `attic.yaml` (1d920de). Test 5 (bf19f8c) pins the result as exact equality with the 185 expected sequences. The report records 49 tests passing, with 96.20% line and 94.29% branch coverage over `src/`, above the plan's 85% floor. The suite and coverage figures come from the executor's report; this step did not rerun them.

complete locally, not CI-verified
