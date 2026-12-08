---
status: testing
phase: 2
fields_version: 1
started: 2026-12-08
updated: 2026-12-08
---

## Items

### 1. The owner's mappings build cleanly
expected: `python -m compose_build mappings.yaml` exits 0, prints nothing to stderr, and writes `build/DefaultKeyBinding.dict`
criterion: AC1
status: pass
first_pass: pass
source: model
evidence: `python -m compose_build mappings.yaml` (after removing build/DefaultKeyBinding.dict) -> exit 0, 0 bytes stderr, build/DefaultKeyBinding.dict written, `plutil -lint` OK. Pinned by tests/test_mappings.py built fixture (exit 0, empty stderr) and tests/test_build.py:32 (default output path). `.venv/bin/pytest --cov=src --cov-branch --cov-report=json` -> `49 passed`; report check -> lines 96.20%, branches 94.29%

### 2. No blank characters; the six repaired values insert real characters
expected: No value in `mappings.yaml` or `attic.yaml` holds a code point in U+E000–U+F8FF, and the built dict (via `plutil -convert json`) maps `times` to ×, `~=` and `=~` to ≈, `/=` and `=/` to ≠, and `SS` to ẞ
criterion: AC2
status: pass
first_pass: pass
source: model
evidence: Scan of mappings.yaml (185 entries) and attic.yaml (13): no private-use code points. Dict via `plutil -convert json`: times=× U+00D7, ~= and =~ = ≈ U+2248, /= and =/ = ≠ U+2260, SS=ẞ U+1E9E. Pinned by test_blank_values_have_real_characters, test_files_hold_no_private_use_character. `.venv/bin/pytest --cov=src --cov-branch --cov-report=json` -> `49 passed`; report check -> lines 96.20%, branches 94.29%

### 3. A private-use value refuses the build
expected: Building a file whose value contains U+E000 exits non-zero, leaves no file at the output path, and the report names the file and line
criterion: AC3
status: pass
first_pass: pass
source: model
evidence: `python -m compose_build -o out.dict pua.yaml` (value x\uE000y) -> exit 1, `pua.yaml:1: 'ab' value holds private-use character U+E000, which renders blank`, no out.dict. Pinned by test_private_use_value_is_reported (E000, F8FF, F0000, 10FFFD; asserts code 1, no output, path:line). `.venv/bin/pytest --cov=src --cov-branch --cov-report=json` -> `49 passed`; report check -> lines 96.20%, branches 94.29%

### 4. No, 00 and 03 insert their symbols
expected: The built dict maps `No` to №, `00` to ‰ and `03` to ↉
criterion: AC4
status: pass
first_pass: pass
source: model
evidence: Built dict: No=№, 00=‰, 03=↉. Pinned by test_keys_stay_as_typed. `.venv/bin/pytest --cov=src --cov-branch --cov-report=json` -> `49 passed`; report check -> lines 96.20%, branches 94.29%

### 5. The 13 clashing emoji live only in the attic
expected: The built dict holds none of bee, beer, rain, rainbow, sun, sunflower, win, wine, ssh, octo, orange, mushroom, chili; each is in `attic.yaml` with its 27ab56b key and value; `ss`, `oc`, `or`, `mu`, `chi` insert ß, ©, ®, μ, χ
criterion: AC5
status: pass
first_pass: pass
source: model
evidence: Built dict holds none of the 13 keys; attic.yaml holds exactly those 13, each equal to `git show 27ab56b:mappings.yaml` key and value; ss=ß oc=© or=® mu=μ chi=χ. Pinned by test_clashing_emoji_are_gone_and_short_names_work, test_attic_holds_the_baseline_entries (fixture byte-identical to 27ab56b:mappings.yaml via cmp). `.venv/bin/pytest --cov=src --cov-branch --cov-report=json` -> `49 passed`; report check -> lines 96.20%, branches 94.29%

### 6. Every other baseline entry survives unchanged
expected: Every other entry of `mappings.yaml` at 27ab56b, the other 76 emoji included, is in the built dict with its baseline value, except `upsilon` (removed) and the six values AC2 fixes
criterion: AC6
status: pass
first_pass: pass
source: model
evidence: All 179 remaining baseline entries from `git show 27ab56b:mappings.yaml` (raw string keys) match the built dict: 0 mismatches, upsilon absent, no sequences beyond the baseline; 185 sequences total. Pinned by test_built_dict_is_the_baseline_less_what_left (exact equality). `.venv/bin/pytest --cov=src --cov-branch --cov-report=json` -> `49 passed`; report check -> lines 96.20%, branches 94.29%

### 7. Test suite passes with coverage over 85%
expected: The test suite passes with at least 85% line and 85% branch coverage over `src/`
criterion: AC7
status: pass
first_pass: pass
source: model
evidence: `.venv/bin/pytest --cov=src --cov-branch --cov-report=json` -> `49 passed`; report check -> lines 96.20%, branches 94.29% (both >= 85 over src/)

### 8. Testing policy agrees with the workflow files
expected: `test-policy check` passes
status: skipped
first_pass: fail
source: model
severity: major
cause: `test-policy check --root .` -> policy-disagrees: git.forge_provider is unset, so the workflow files were not compared (enforcement unavailable; no git remote is configured)
reason: Owner's decision (2026-12-08, as in Phase 1): no GitHub remote or forge for this project; verification runs locally, so the GitHub Actions comparison this check needs does not apply.

## Summary

total: 8
passed: 7
failed: 0
pending: 0
skipped: 1
blocked: 0
reworked: 1
