---
phase: 4
status: complete
completed: 2026-12-08
---

# Phase 4: Greek by lead - Summary

Every Greek letter is now `*` plus its RFC 1345 lead letter (48 entries, lower case and capital) in the owner's `mappings.yaml`, with nine names kept for the hard-to-recall letters, the other 23 names retired and `sum` giving ∑.

## What shipped

- The `# greek` section rewritten to 48 quoted `"*x"` entries plus `eta`, `theta`, `Theta`, `xi`, `Xi`, `psi`, `Psi`, `omega`, `Omega` - `mappings.yaml:76-133`
- `sum` → ∑ (U+2211) in place of `Sigma` - `mappings.yaml:66`
- The owner-file pin moved from 185 to 211 sequences, with the `*` leads, kept names and retired names asserted - `tests/test_mappings.py:121-127`
- An unquoted `*a` key pinned as a refused malformed input - `tests/test_malformed.py`

## Commits

| Plan | Task | Commit | Description |
|---|---|---|---|
| 1 | 1 | 2cbb1f1 | Replace the greek section with the RFC 1345 leads, add `sum`, move the owner-file pin to 211 |
| 1 | 2 | d85c9b3 | Pin the refusal of an unquoted `*` key |

## Deviations

None - plans executed as written.

## Open items

- The optional human check (`§*l`, `§*W`, `§psi` in a restarted TextEdit) is not run here; per CONTEXT D-07 /cad-verify records it `skipped`.

## Goal check

The two commits plausibly deliver the goal. `mappings.yaml` holds 48 `*` entries whose lower-case leads map exactly to U+03B1-U+03C9 less U+03C2 and whose capital leads map exactly to U+0391-U+03A9 less U+03A2 (checked by loading the file and comparing code-point sets: both `True`). The nine kept names sit at `mappings.yaml:125-133`, `sum: ∑` at `mappings.yaml:66`, and `grep` finds no `Sigma`, `alpha`, `mu` or `chi` key. The 211-sequence total is asserted at `tests/test_mappings.py:122`, and the full suite passes (`61 passed`); the executor's report records coverage at 96.69% lines and 91.86% branches over `src/`, and the direct build of a file with an unquoted `*a` exiting 1 with `bad.yaml:2` named and no output file. Nothing under `src/` changed (`git show --stat` touches only `mappings.yaml` and the two test files), as the plan's scope required. The one unverified claim is the live typing check in TextEdit, which is optional by the owner's decision.

complete locally, not CI-verified
