---
status: testing
phase: 1
fields_version: 1
started: 2026-12-07
updated: 2026-12-07
---

## Items

### 1. Keys read as typed
expected: Building a file with `No: №`, `00: ‰`, `13: ⅓`, `on: a` and `yes: b` produces five separate sequences `No`, `00`, `13`, `on` and `yes`, each inserting its own character in the built dict
criterion: AC1
status: pass
first_pass: pass
source: verifier
evidence: tests/test_build.py::test_yaml_typed_keys_stay_separate passed by name; reader.py:41 composes with BaseLoader and keeps every pair, wired through __main__.py:61-72.

### 2. Owner's file beats a lower file
expected: An owner file with `win` above a lower file with `wine` and `win` builds a dict whose `win` inserts the owner's value and has no `wine`, and the report names both dropped sequences `win` and `wine`, each with the lower file's name
criterion: AC2
status: pass
first_pass: pass
source: verifier
evidence: tests/test_layers.py::test_owner_wins_exact_and_shadowed passed by name: exit 0, win = ✌, no wine, dropped {win, wine} reported with the lower file's path (conflicts.py:34-63).

### 3. Baseline 27ab56b mappings are refused
expected: Building the fixture copied from `mappings.yaml` at 27ab56b exits non-zero, leaves no file at the output path, and lists the duplicate `chi` and the ten shadowed pairs bee→beer, chi→chili, mu→mushroom, oc→octo, or→orange, rain→rainbow, ss→ssh, sun→sunflower, up→upsilon, win→wine
criterion: AC3
status: pass
first_pass: pass
source: verifier
evidence: Fixture cmp-identical to 27ab56b:mappings.yaml; tests/test_owner_conflicts.py::test_baseline_mappings_are_refused[False] and [True] passed by name: exit 1, output absent (including after an earlier build), duplicates {chi}, exactly the ten shadow pairs.

### 4. Lower-file conflict resolved by precedence
expected: An owner file with two lower files that conflict only with each other exits zero, keeps the higher lower file's entry, and the report names the dropped sequence and its file
criterion: AC4
status: pass
first_pass: pass
source: verifier
evidence: tests/test_layers.py::test_higher_lower_file_wins passed by name: exit 0, ab = 1 from L1, ab and abc reported dropped from L2 with L2's path.

### 5. Special characters survive the dict
expected: Values containing `}`, `": `, `"` and `\` appear exactly as written after `plutil -convert json` of the built dict, and `plutil -lint` passes on it
criterion: AC5
status: pass
first_pass: pass
source: verifier
evidence: tests/test_emit.py::test_special_characters_round_trip passed by name: plutil -lint OK and every value and key character round-trips through plutil -convert json (emit.py:32-33).

### 6. Suite passes with coverage gate
expected: The test suite passes with at least 85% line and 85% branch coverage over `src/`
criterion: AC6
status: pass
first_pass: pass
source: verifier
evidence: Coverage gate script exits 0 on coverage.json (01:04:16, newer than all src/tests files, all five src files present): lines 95.68%, branches 93.55%. 32 tests collected; 9 run by name passed; suite exit status from the main session's run.

### 7. Default output stays in the repo
expected: `python -m compose_build OWNER` with no `-o` writes `build/DefaultKeyBinding.dict` inside the repo (git-ignored), which passes `plutil -lint`, and writes nothing under `~/Library/KeyBindings/`
status: pass
first_pass: pass
source: verifier
evidence: REPO_ROOT resolves to /Users/atom/compose (__main__.py:17, probe); build/DefaultKeyBinding.dict is git-ignored; tests/test_build.py::test_default_output_is_repo_build_not_cwd passed by name (dict under patched root, plutil -lint OK, cwd empty).

### 8. Today's mappings.yaml is refused
expected: Building the live `mappings.yaml` exits non-zero, lists its problems, and leaves no dict at the output path
status: pass
first_pass: pass
source: verifier
evidence: mappings.yaml is cmp-identical to the 27ab56b fixture; spot-check build to a scratch -o path printed 13 problems, exit 1, and removed the stale file pre-placed there.

### 9. A duplicate key on one line of the owner's file is refused with a report
expected: behavior wrong - a same-line duplicate (flow mapping) is not reported as a conflict and crashes with an uncaught CollisionError, leaving an earlier dict at the output path, against the goal's 'reports or refuses every conflict', BLD-04 and D-05
origin: verifier
status: pass
first_pass: fail
source: model
evidence: 120ad0d: build ok.yaml -o o9.dict, then `{tm: x, tm: y}` -o o9.dict -> 'dup.yaml:1: duplicate 'tm', also at line 1', 'build refused: 2 problem(s)', exit=1, o9.dict absent; tests/test_owner_conflicts.py::test_same_line_duplicate_is_refused passes (37 passed)
reported: behavior wrong - a same-line duplicate (flow mapping) is not reported as a conflict and crashes with an uncaught CollisionError, leaving an earlier dict at the output path, against the goal's 'reports or refuses every conflict', BLD-04 and D-05
severity: major
cause: owner_problems (src/compose_build/conflicts.py:16) tells duplicates apart by line number only (`n != e.line`), so two keys on one line never count as a duplicate. The entries reach build_tree, which raises CollisionError (src/compose_build/emit.py:27). main (src/compose_build/__main__.py:72) does not catch it, so _remove_output never runs and the earlier dict stays.
fix: 120ad0d, retest

### 10. The -o guard keeps the build out of ~/Library/KeyBindings/ whatever the path's case
expected: behavior wrong - the live-folder guard compares paths case-sensitively on a case-insensitive filesystem, so a differently cased -o path writes into, or on refusal deletes from, the live folder, against D-07
origin: verifier
status: pass
first_pass: fail
source: model
evidence: 5cb0bcf: HOME=scratch with Library/KeyBindings/DefaultKeyBinding.dict holding '{}'; refused build with -o $HOME/library/keybindings/DefaultKeyBinding.dict -> 'error: refusing to write inside .../Library/KeyBindings', exit=2, stand-in still '{}'; tests/test_build.py::test_live_folder_guard_ignores_case passes
reported: behavior wrong - the live-folder guard compares paths case-sensitively on a case-insensitive filesystem, so a differently cased -o path writes into, or on refusal deletes from, the live folder, against D-07
severity: major
cause: _parse (src/compose_build/__main__.py:29-30) compares the resolved -o path with ~/Library/KeyBindings using a case-sensitive Path.is_relative_to. On case-insensitive APFS, `~/library/keybindings/...` names the same folder but passes the check, so a refused build's _remove_output (__main__.py:48-56) unlinks the live dict.
fix: 5cb0bcf, retest

### 11. Non-UTF-8 input is reported with file and line instead of a traceback
expected: behavior wrong - a file that is not UTF-8 ends in an uncaught UnicodeDecodeError rather than a file:line problem, and an earlier dict at the output path survives, against D-08 and D-05's no-dict-on-refusal
origin: verifier
status: pass
first_pass: fail
source: model
evidence: 224257e: build ok.yaml -o o11.dict, then latin-1 file -> 'latin.yaml:2: not UTF-8 (byte 0xe9)', exit=1, o11.dict absent; missing file -> 'nope.yaml: cannot read: No such file or directory', exit=1, no traceback; surrogate escape reported by tests/test_malformed.py::test_surrogate_escape_is_reported; suite 37 passed, lines 96.02%, branches 93.75%
reported: behavior wrong - a file that is not UTF-8 ends in an uncaught UnicodeDecodeError rather than a file:line problem, and an earlier dict at the output path survives, against D-08 and D-05's no-dict-on-refusal
severity: minor
cause: read_file (src/compose_build/reader.py:39-45) catches only yaml.YAMLError around open/compose_all. A UnicodeDecodeError (non-UTF-8 bytes) or a FileNotFoundError escapes main uncaught, so no file:line problem is printed and _remove_output never runs.
fix: 224257e, retest

### 12. Testing policy agrees with the workflow files
expected: `planning.mjs test-policy check --root .` passes
status: skipped
first_pass: fail
source: model
evidence: node planning.mjs test-policy check --root . -> {"ok":false,"reason":"policy-disagrees","enforcement":"unavailable"}
reported: I'm not creating shit on github, work locally
cause: test-policy check answered policy-disagrees: git.forge_provider is unset, so the workflow files were not compared; run /cad-config --testing, or name the forge with config.mjs set git.forge_provider=<provider>. enforcement: unavailable, publish_authorized: false.
reason: Owner's decision: no GitHub remote or forge for this project; verification runs locally, so the GitHub Actions comparison this check needs does not apply.

## Summary

total: 12
passed: 11
failed: 0
pending: 0
skipped: 1
blocked: 0
reworked: 4
