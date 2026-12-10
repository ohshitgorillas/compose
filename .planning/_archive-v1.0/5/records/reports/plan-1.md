PLAN COMPLETE
Plan: .planning/phases/5/PLAN.md
Tasks: 6 of 6
| Task | Commit | Note |
|---|---|---|
| 1 - Escape modifier characters in dict keys | 26e9254 | `_key` escapes `^ ~ $ @ # \` in keys at every level; values via `_quote` unchanged. test_emit + test_mappings green (10 passed, 211 equality held); built dict shows `\^` `\~` under `§`, `\~` under n, N, =, no bare `^`/`~`. Full suite deferred to the one end-of-plan run per the executor contract. |
| 2 - AppKit key-event probe | 3201364 | `tests/key_probe.swift` (JSON array on stdin -> JSON array out, fresh NSTextView per sequence, `view.keyDown`), session fixture `key_probe` in conftest (fails, never skips, 300 s compile timeout), `tests/test_key_events.py` with sentinel `qz` -> `sentinel-5`. 1 passed. Falsification with the escape reverted: `^2`->`^2`, `~=`->`~=`, `=~`->`~`, `n~`->`~`, while `*l` and the sentinel stayed right; escape restored (git diff clean) before commit. |
| 3 - Generate accents.yaml | 2d1fd43 | `src/compose_build/accents.py` (module-level `LEADS`, `REPO_ROOT` patchable; `compose`, `text`, `main`); committed `accents.yaml` with 44 entries in lead order. Run twice from /tmp, `cmp` exit 0. 4 tests pass; coverage of accents.py 95%, only the `__main__` guard line uncovered. |
| 4 - Move `~n`/`~N` out of mappings.yaml | f4b4bb4 | Two lines deleted; pin now 209. Owner-only build exit 0, empty stderr; test_mappings + test_key_events 9 passed. |
| 5 - Pin the layered build | 9ed5584 | `owner_expected()` shared helper (209), hand-written `ACCENT_ROWS` table (44), new `test_layered_build_with_accents`: exit 0 + empty stderr, 253-sequence equality, AC1/AC2 literal pins, AC3 raw-key checks and a no-bare-key walk. test_mappings 9 passed; layered CLI build exit 0, empty stderr. |
| 6 - Type the accent leads | 5454b61 | Scratch build is mappings + accents + sentinel; probe types all 15 AC4 sequences; 1 passed. Final suite `pytest --cov=src --cov-branch --cov-report=json`: 67 passed; report check exit 0, lines 96.75%, branches 91.30% (AC7). |
Deviations: none
Open items: none
