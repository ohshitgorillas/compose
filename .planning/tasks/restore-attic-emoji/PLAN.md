# Task plan: restore-attic-emoji

On the owner's decision (2026-12-15): 🙏 is `ty` (was `wai`), and ten emoji come back from `attic.yaml`.

## Task 1: mappings, attic and the attic test

- **Files:** mappings.yaml, attic.yaml, tests/test_mappings.py
- **Action:** In mappings.yaml rename `wai` to `ty`; add `mushroom` 🍄, `chili` 🌶, `sunflower` 🌻, `rainbow` 🌈, `wine` 🍷, `beer` 🍺, `"bee "` 🐝, `shh` 🤫 (was `ssh`), `kraken` 🐙 (was `octo`) and `oj` 🍊 (was `orange`). Remove those ten from attic.yaml, leaving `sun`, `rain` and `win`. The attic test stops pinning the 13 keys: every attic entry must be a 27ab56b baseline entry unchanged, and no attic sequence may also be in mappings.yaml.
- **Verify:** `python -m compose_build mappings.yaml accents.yaml pinyin.yaml ipa.yaml` exits 0 and prints only `merged duplicate` lines; the built dict gives 🙏 for `ty` and has no `wai`. Testing scope: the existing whole-file tests already hold the build to mappings.yaml; only the attic test changes. `pytest --cov=src --cov-branch` passes with coverage at or above 85%.

## Task 2: records

- **Files:** .planning/PROJECT.md
- **Action:** Add the change to the validated list and note it on the attic Key Decisions row.
- **Verify:** `grep -n "ty" .planning/PROJECT.md` shows the new validated line.

## Outcome

- Shipped as planned: `ty` gives 🙏, ten emoji are back in mappings.yaml, and attic.yaml holds `sun`, `rain` and `win`.
- Commits: 8ee6a36 (mappings, attic, attic test), 8c40985 (PROJECT.md).
- 76 tests pass; coverage 96.77% lines, 90.57% branches. No deviations.
