---
phase: 4
plan: 1
requirements:
  - GRK-01
  - GRK-02
  - GRK-03
files:
  - mappings.yaml
  - tests/test_mappings.py
  - tests/test_malformed.py
---

# Phase 4: Greek by lead - Plan 1: Greek as star then a letter

## Goal

Any Greek letter is two keys, `*` then a letter, with names kept only for the letters that are hard to recall.

## Must be true when done

- `python -m compose_build mappings.yaml` exits 0 with nothing on stderr. In the built dict, `*` plus each of the 24 RFC 1345 lead letters inserts its Greek letter: the lower-case leads give U+03B1-U+03C9 without U+03C2, and the capital leads give U+0391-U+03A9 without U+03A2 (`*y` η, `*h` θ, `*c` ξ, `*q` ψ, `*w` ω, `*W` Ω).
- `eta`, `theta`, `Theta`, `xi`, `Xi`, `psi`, `Psi`, `omega` and `Omega` still insert η θ Θ ξ Ξ ψ Ψ ω Ω, and none of the 23 retired names (`alpha` … `chi`, D-04) is a sequence.
- `sum` inserts ∑ (U+2211), `*S` inserts Greek Σ (U+03A3), and `Sigma` is not a sequence.
- The built dict holds exactly 211 sequences: the 185 from Phase 2, less the 23 retired names, plus the 48 `*` entries and `sum`. Every carried-over sequence keeps its value.
- A mapping file whose key is an unquoted `*a` is refused: non-zero exit, no file at the output path, and the report names the file and line.
- The test suite passes with at least 85% line and 85% branch coverage over `src/`.
- (human-verify: needs the owner typing in a restarted TextEdit) After `python -m compose_build.install mappings.yaml` and a restart of TextEdit, `§*l`, `§*W` and `§psi` give λ, Ω and ψ. This check is optional by the owner's decision of 2026-12-08 on Phase 3 AC5, carried forward in CONTEXT D-07: /cad-verify records it `skipped` with that decision as the reason and does not ask again.

## Context

- D-01: the Greek entries go in the owner's own `mappings.yaml`, in its `# greek` section in place of the retired names. Add no mapping file. A clash refuses the build (Phase 1 D-05), so the build itself guards against prefix shadows.
- D-02/D-03/D-04/D-05 fix the 24 leads, the quoted-key form, the nine kept names, the 23 removed names and `sum` → ∑. D-06 supersedes Phase 2's `mu`/`chi` and 185-sequence pins with the 211 set.
- Out of scope: any change under `src/` (build, install, restore), final sigma ς, variant and accented Greek, and `attic.yaml`. `mushroom` and `chili` stay in the attic, and the existing `ATTIC_KEYS` assertions stay as they are.
- The tests pin the owner's file through the `built` fixture, `sequences`, `expected_from_baseline` and `test_built_dict_is_the_baseline_less_what_left` in `tests/test_mappings.py`, and malformed input through `refused` and `test_malformed_shapes_are_reported` in `tests/test_malformed.py`.

## Tasks

### Task 1: Replace the greek section with the RFC 1345 leads and move the owner-file pin to 211

- **Files:** mappings.yaml (`# greek` section, `# math` section), tests/test_mappings.py (`test_clashing_emoji_are_gone_and_short_names_work`, `expected_from_baseline`, `test_built_dict_is_the_baseline_less_what_left`)
- **Action:** In `mappings.yaml`, rewrite the `# greek` section so it holds exactly these entries:
  - 48 `*` entries per D-02. The lower-case leads `a b g d e z y h i k l m n c o p r s t u f x q w` map to α β γ δ ε ζ η θ ι κ λ μ ν ξ ο π ρ σ τ υ φ χ ψ ω. The same leads in upper case map to the matching capitals Α … Ω.
  - The nine names of D-04 with their current values unchanged: `eta`, `theta`, `Theta`, `xi`, `Xi`, `psi`, `Psi`, `omega`, `Omega`.

  Remove the 23 names D-04 lists, `Sigma` included. Write every `*` key double-quoted (`"*a": α`), because a bare `*a` is a YAML alias and refuses the build (D-03). Write values as literal characters, matching the rest of the file. That is the planner's choice: CONTEXT leaves it open, and AC1 checks the built dict either way. Every value must be the Greek-block code point: μ is U+03BC, not the micro sign U+00B5, and Ω is U+03A9, not the ohm sign U+2126. Order the section as the 24 lower-case leads, then the 24 capitals, then the nine names.

  Add `sum: ∑` (U+2211) to the `# math` section, beside `div`/`sqrt`, because ∑ is a math operator, not a Greek letter. CONTEXT D-05 leaves the section to the planner. Touch nothing else in the file, `attic.yaml` included.

  In `tests/test_mappings.py`, move the Phase 2 pins that D-06 supersedes:
  - Drop `mu` and `chi` from the short-name assertion in `test_clashing_emoji_are_gone_and_short_names_work`. Keep `ss`, `oc`, `or` and the `ATTIC_KEYS` disjointness check as they are.
  - Change the expected dict that `test_built_dict_is_the_baseline_less_what_left` compares against. It becomes the current baseline-derived set less the 23 D-04 names, plus `sum` → U+2211, plus the 48 `*` entries, and the count pin becomes 211.

  Derive the 48 expected values independently of `mappings.yaml`. Zip the D-02 lead string, which is already in Greek code-point order, against U+03B1-U+03C9 without U+03C2 for lower case, and against U+0391-U+03A9 without U+03A2 for capitals. This is the planner's choice of expectation source, and it is AC1's statement verbatim. Also pin as literals the six SC1 examples (`*y` η, `*h` θ, `*c` ξ, `*q` ψ, `*w` ω, `*W` Ω), `*S` → U+03A3 and `sum` → U+2211. The literals catch an error in the lead string itself, which the zip would carry into both sides.

  Never read the expectation back from `mappings.yaml`, because a test built that way passes whatever the file says.
- **Verify:** `.venv/bin/python -m compose_build mappings.yaml -o <scratch>/d.dict` exits 0 and prints nothing to stderr. `.venv/bin/pytest tests/test_mappings.py` passes.

  Testing scope:
  - Outcomes: AC1-AC4, meaning the 48 leads, the nine kept names, the 23 absent names, `sum`/`*S`/no `Sigma`, exactly 211 sequences and unchanged carried-over values.
  - Already covered: the `built` fixture checks the exit code and empty stderr, the attic and repaired-value tests still hold, and the build's conflict check refuses any prefix clash `sum` or a `*` key could cause.
  - Added: the one full-dict equality against the independently derived 211 set (covers AC1-AC4 at once), plus the eight literal pins.
  - Sufficient evidence: that equality passes and the old 185 pin no longer exists. Stop there. Add no per-letter parametrized test and no separate absence test, because the equality already fails on any of them.
  - Falsifiable: swapping `*y` and `*h` in `mappings.yaml`, or writing U+00B5 for `*m`, makes the test fail.

### Task 2: Pin the refusal of an unquoted `*` key

- **Files:** tests/test_malformed.py (`test_malformed_shapes_are_reported`)
- **Action:** Add one row to the existing parametrize table of `test_malformed_shapes_are_reported`. The row is a two-line file whose second line has an unquoted `*a` key with a Greek value (first line a valid entry), expecting line 2 and the text `not valid YAML`.

  The existing `refused` helper already asserts exit 1, no file at the output path and no traceback. Pin only `<path>:2: not valid YAML`, not PyYAML's alias wording, because AC5 asks for the file and line and CI does not pin the PyYAML version.

  Change nothing under `src/`: the reader already reports this case, as shown by a planning probe on 2026-12-08 that printed `bad.yaml:2: not valid YAML: found undefined alias 'a'` and exited 1.
- **Verify:** `.venv/bin/pytest tests/test_malformed.py` passes, including the new row. Then run the full suite with the project's coverage commands: `.venv/bin/pytest --cov=src --cov-branch --cov-report=json` passes, and `node .github/cadence/coverage-report-check.mjs --format python --report coverage.json` exits 0 with lines and branches at 85% or more (AC7). The required CI job `test` runs the same two commands.

  Testing scope:
  - Outcome: AC5.
  - Already covered: exit code, empty output path and no traceback, through `refused`. General YAML errors are covered by the `a: [` row.
  - Added: one row for the bare-alias form D-03 names.
  - Stop there. `src/` is unchanged, so the coverage figures should not move. A shortfall would be pre-existing and is reported, not chased.

## Notes

- Plan shape: one plan, as CONTEXT directs. Both tasks are sequential in one plan file. Task 1 keeps the data and its pin together, so the suite is never red between commits.
- AC6, the owner's live check, has no task because it writes no file. It is carried in "Must be true" with its human-verify tag. It is optional only by the owner's decision recorded in CONTEXT D-07, not on this plan's authority.
- Flagged assumption carried from CONTEXT: `*` fires as a literal key in a key-binding dict, unlike `^` and `~` in Phase 3. If AC6 shows `§*l` does nothing, the lead must change, which reopens GRK-01.
- Phase 2's AC5 `mu`/`chi` clause and its AC6 185-sequence pin are superseded by D-06. A cross-phase verify should read their removal that way, not as a regression.
- Recalled from phases/1/SUMMARY.md (phase 1): a missing mapping-file path ends in a traceback, and a duplicate key inside a flow mapping is not reported. Neither bears on this phase's data, and both are under `src/`, which this phase does not touch. The current suite already has `test_missing_file_is_reported` passing.
