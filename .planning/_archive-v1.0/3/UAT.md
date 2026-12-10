---
status: testing
phase: 3
fields_version: 1
started: 2026-12-08
updated: 2026-12-08
---

## Items

### 1. Install backs up the live dict and puts the build live
expected: With a scratch HOME holding a known earlier live dict, `python -m compose_build.install mappings.yaml` exits 0; the live dict is byte-identical to build/DefaultKeyBinding.dict; backups/ holds exactly one DefaultKeyBinding-<YYYYMMDD-HHMMSS>.dict, byte-identical to the earlier dict
criterion: AC1
status: pass
first_pass: pass
source: model
evidence: Scratch HOME with live dict 'earlier dict': `python -m compose_build.install mappings.yaml` -> exit 0, printed 'backed up the live dict to .../backups/DefaultKeyBinding-20261208-100145.dict'; `cmp live build/DefaultKeyBinding.dict` -> identical; backups/ holds that one file, content 'earlier dict'; no temp file left. Test: tests/test_install.py::test_install_backs_up_then_puts_build_live asserts the same (bytes, one backup, name regex). Suite: `pytest --cov=src --cov-branch` -> 60 passed.

### 2. Restore puts the newest backup back, twice the same
expected: After the install, `python -m compose_build.restore` exits 0, the live dict is byte-identical to the backup, the backup is still present; a second restore leaves the live dict byte-identical to the same backup
criterion: AC2
status: pass
first_pass: pass
source: model
evidence: After the AC1 install: `python -m compose_build.restore` -> exit 0, 'restored .../DefaultKeyBinding-20261208-100145.dict'; `cmp live backup` -> identical; second restore -> exit 0, still identical; backups/ still holds the one file. Test: tests/test_restore.py::test_restore_puts_the_backup_back_twice (loops twice, asserts bytes and unchanged backups).

### 3. A refused build leaves live dict and backups untouched
expected: Installing an owner file with a duplicate sequence exits non-zero; live dict and backups folder (names and bytes) unchanged; `python -m compose_build mappings.yaml -o ~/Library/KeyBindings/DefaultKeyBinding.dict` still exits non-zero without writing
criterion: AC3
status: pass
first_pass: pass
source: model
evidence: Scratch HOME with live dict + one backup: install of an owner file with `tm` twice -> 'duplicate tm ... build refused: 2 problem(s)', exit 1; shasum of every file under HOME identical before and after. `python -m compose_build mappings.yaml -o $HOME/Library/KeyBindings/DefaultKeyBinding.dict` -> 'refusing to write inside .../Library/KeyBindings', exit 2, files still identical. Tests: test_install.py::test_refused_build_leaves_live_dict_and_backups, test_build.py::test_live_keybindings_folder_is_a_usage_error, ::test_live_folder_guard_ignores_case.

### 4. Empty cases and same-second backups
expected: Install with no live dict exits 0, writes the live dict, creates no backup file; restore with no backup exits non-zero and leaves the live dict byte-identical; two installs with the same backup timestamp leave two backups, each byte-identical to the dict live before its install
criterion: AC4
status: pass
first_pass: pass
source: model
evidence: Empty scratch HOME: install -> 'no live dict at ...; nothing to back up', exit 0, live == build (cmp), KeyBindings holds only DefaultKeyBinding.dict (no backups/). Restore -> 'no backup to restore in .../backups' on stderr, exit 1, live dict cmp-identical. Same-second: tests/test_install.py::test_same_second_installs_keep_both_backups (clock seam install.now fixed) -> 1 passed; asserts -093005.dict == dict A and -093005-2.dict == dict B.

### 5. Real install: §tm gives ™ in a restarted TextEdit; record §^2 and §~n
expected: After a real install and TextEdit restart, typing §tm gives ™; what §^2 and §~n produce is recorded as Phase 5 input (human-verify: needs the owner typing in a restarted TextEdit)
criterion: AC5
status: skipped
first_pass: fail
source: model
reported: ™ ^2 ~n
cause: No automated check exists: whether a Cocoa app picks up the installed dict and turns §tm into ™ can only be seen by typing in a restarted TextEdit on this Mac, and the real install writes the owner's live ~/Library/KeyBindings, which D-07 reserves for the owner. Under the testing policy a person cannot certify a required item, so it stays failed until the owner decides.
reason: The owner decided to make AC5 optional (no automated check exists under the testing policy) and ran it anyway. Real install 2026-12-08 10:07, TextEdit restarted: §tm gave ™ (works). §^2 produced literal '^2' and §~n produced literal '~n', so neither ² nor ñ. ^ and ~ do not work as leads as currently written in the dict. Recorded as Phase 5 input under D-09, not as a Phase 3 failure.

### 6. Suite passes with coverage floor
expected: The test suite passes with at least 85% line and 85% branch coverage over src/
criterion: AC6
status: pass
first_pass: pass
source: model
evidence: `.venv/bin/python -m pytest --cov=src --cov-branch --cov-report=json` -> 60 passed; `node .github/cadence/coverage-report-check.mjs --format python --report coverage.json` -> lines 96.69% meets 85, branches 91.86% meets 85, exit 0. Runs locally; CI enforcement unavailable (git.forge_provider unset), so not CI-verified.

### 7. Install and restore say what they did
expected: Install prints the backup path (or that there was no live dict) and a reminder to restart apps; restore prints which backup it put back and the same reminder
status: pass
first_pass: pass
source: model
evidence: Install printed 'backed up the live dict to <backup path>' then 'Quit and reopen apps to see the change.'; with no live dict it printed 'no live dict at <path>; nothing to back up' and the reminder; restore printed 'restored <backup path>' and the reminder (end-to-end runs in scratch HOMEs). Tests assert the path and 'reopen' in output.

### 8. Testing policy agrees with the workflow files
expected: `test-policy check` passes
status: skipped
first_pass: fail
source: model
cause: test-policy check returned policy-disagrees: git.forge_provider is unset, so the workflow files were not compared (enforcement: unavailable). Fix: name the forge (config.mjs set git.forge_provider=github, or /cad-config --testing).
fix: left open: the owner chose to leave git.forge_provider unset
reason: The owner decided to leave git.forge_provider unset: this repo has no remote and no CI, so the workflow files are not compared. Same decision as the Phase 1 and Phase 2 policy items, which were skipped on it.

## Summary

total: 8
passed: 6
failed: 0
pending: 0
skipped: 2
blocked: 0
reworked: 2
