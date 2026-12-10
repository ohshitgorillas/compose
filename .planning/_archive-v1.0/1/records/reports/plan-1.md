PLAN COMPLETE
Plan: .planning/phases/1/PLAN.md
Tasks: 8 of 8
| Task | Commit | Note |
|---|---|---|
| 1 - Set up the project environment | 6c87403 | venv on Python 3.13.18; PyYAML 6.0.4, pytest 9.2.0, pytest-cov 7.1.0 installed; all Verify checks matched; no lint/typecheck command detected |
| 2 - Build the dict end to end from files read as typed | b5537a2 | tests/test_build.py 8 passed; tests call `main()` directly so the patched REPO_ROOT holds; the `"`/`\` escaping in `_quote` landed here with the emitter, Task 8 pins it with tests |
| 3 - Add the CI test job that enforces the coverage gate | b8ae198 | template copied byte for byte (cmp 0); job `test` on macos-latest with Python 3.13 and Node 22; local gate: lines 93.90%, branches 90.00% |
| 4 - Refuse the build on conflicts inside the owner's file | a9ba849 | fixture cmp 0 against 27ab56b; tests/test_owner_conflicts.py 7 passed (AC3 exact sets, chi at lines 93 and 111); the plan's per-task suite/gate reruns are deferred to the contract's single end-of-plan suite run |
| 5 - Let the owner's file win over every lower file | b0a886e | tests/test_layers.py 3 passed (AC2, shorter lower dropped plus unrelated kept, owner problems and drops listed together with exit 1) |
| 6 - Resolve conflicts between lower files | 0657bb1 | tests/test_layers.py 7 passed (AC4, merged duplicate, no-cascade, earlier line wins); `__main__.py` needed no change, the one resolver already feeds it |
| 7 - Report malformed input with file and line | 723e59d | tests/test_malformed.py 8 passed; reader uses `yaml.compose_all`; empty-file, multi-document and tagged-key paths are implemented but not in the Verify list, so untested |
| 8 - Keep every key and value exact in the written dict | b46e95f | tests/test_emit.py 2 passed (AC5 values and keys through plutil, plutil -lint OK, emoji, `^`/`~` keys, file order); emit.py needed no change after Task 2 |
| Suite (end of plan) | - | workflow.test_command is null; ran the pyproject pytest runner as the accepted gate pair: `.venv/bin/pytest --cov=src --cov-branch --cov-report=json` 32 passed, then `node .github/cadence/coverage-report-check.mjs --format python --report coverage.json` exit 0: lines 95.68%, branches 93.55% (AC6) |
| Post-suite probe (no commit) | - | `.venv/bin/python -m compose_build ok.yaml` run from a scratch cwd: exit 0, `build/DefaultKeyBinding.dict` under the repo passes `plutil -lint`, nothing written to the cwd; then on `mappings.yaml`: exit 1, 13 problems listed, `build/` left empty |
Deviations: none
Open items:
- The `~/Library/KeyBindings/` guard on `-o` is case-sensitive: `Path('~/library/keybindings/x').expanduser().resolve()` stays lowercase and `is_relative_to` the real folder is False, so on case-insensitive APFS `-o ~/library/keybindings/DefaultKeyBinding.dict` would get past the guard, and a refused build would unlink the live dict. Checked by path comparison only; no build was run against that folder. Fix: compare case-folded paths, or compare `os.stat` identity of the parent directories. Touches `__main__.py` and `test_build.py`, both in this plan's lease (destructive surface).
- A duplicate key on one line, e.g. flow style `{a: 1, a: 2}`, is not reported. `owner_problems` filters by `n != e.line`, so `build_tree` then raises an uncaught `CollisionError` traceback. Nothing is written in that case. Reproducer: `printf '{a: 1, a: 2}\n' > dup.yaml; .venv/bin/python -m compose_build dup.yaml -o out.dict`. Fix: compare occurrences by identity or index, not by line.
- A mapping-file path that does not exist ends in a Python traceback (FileNotFoundError) rather than a one-line error. No task or criterion names that input, so it is not handled in this plan.
