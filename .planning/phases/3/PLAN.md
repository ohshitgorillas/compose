---
phase: 3
plan: 1
requirements:
  - INST-01
  - INST-02
files:
  - src/compose_build/live.py
  - src/compose_build/install.py
  - src/compose_build/restore.py
  - tests/test_install.py
  - tests/test_restore.py
---

# Phase 3: Safe install - Plan 1: Install and restore the live dict

## Goal

The owner can put a build live, and take it back, with one command each.

## Must be true when done

- With HOME set to a scratch folder whose `Library/KeyBindings/DefaultKeyBinding.dict` holds an earlier dict, `HOME=<scratch> .venv/bin/python -m compose_build.install mappings.yaml` exits 0. The live dict is then byte-identical to `build/DefaultKeyBinding.dict`. `Library/KeyBindings/backups/` holds exactly one file, named `DefaultKeyBinding-<YYYYMMDD-HHMMSS>.dict` and byte-identical to the earlier dict. The command prints that backup's path and a reminder that apps must be restarted (AC1, D-02, D-08).
- After that install, `HOME=<scratch> .venv/bin/python -m compose_build.restore` exits 0. The live dict is byte-identical to the backup, the backup is still there, and nothing new appears in `backups/`. A second restore leaves the same bytes. The command prints which backup it put back and the restart reminder (AC2, D-03, D-08).
- With HOME set to a scratch folder, installing an owner file that holds a duplicate sequence exits non-zero. The live dict and every backup keep their names and bytes. The build's `-o` guard still refuses a path inside the live folder without writing. `test_live_keybindings_folder_is_a_usage_error` and `test_live_folder_guard_ignores_case` in `tests/test_build.py` settle that, and the `-o` command is never run by hand (AC3, D-01).
- With HOME set to a scratch folder: with no live dict, install writes one and makes no backup, and says there was no live dict. With no backup, restore exits non-zero with a one-line message and leaves the live dict byte-identical. Two installs in the same second leave two backups, the second with a `-2` suffix, each byte-identical to the dict that was live before its install (AC4, D-02, D-05).
- With HOME set to a scratch folder, if the replace step fails, the live dict is still the complete old dict and no temporary file is left in the live folder (D-06).
- After a real install on this Mac and a restart of TextEdit, the owner types `§tm` and gets ™. What `§^2` and `§~n` produce is written in this phase's UAT as the input to Phase 5's lead choice. A wrong `§tm` fails the phase; a wrong `^` or `~` is a recorded finding (AC5, D-09). (human-verify: needs the owner typing in a restarted TextEdit)
- The test suite passes with at least 85% line and 85% branch coverage over `src/` (AC6).

## Context

- Locked decisions D-01 to D-09 in `.planning/phases/3/CONTEXT.md`. Install and restore are new modules. `src/compose_build/__main__.py` is not changed: its `_parse` live-folder guard, `_remove_output` and `_write_atomic` stay as they are (D-01). Install reaches the build only through `main`.
- Module layout (planner's call under D-04): `src/compose_build/live.py` holds what both commands share: the live folder, the backup naming, choosing the newest backup, and the one-step byte replace. `src/compose_build/install.py` and `src/compose_build/restore.py` are thin command modules, each runnable with `python -m`.
- Test seams already exist. `tests/conftest.py` has `write_yaml`. `tests/test_owner_conflicts.py` patches `cli.REPO_ROOT`. `tests/test_build.py` patches HOME, and its `test_live_keybindings_folder_is_a_usage_error` and `test_live_folder_guard_ignores_case` already cover AC3's `-o` clause.
- Real-HOME safety (D-07): no executor command and no test may reach the real `~/Library/KeyBindings`. Every hand-run install or restore command in this plan carries `HOME=<scratch>`.
- Out of scope: any change to what the build reads, checks or emits; how `^` and `~` are written in the dict; pruning backups; Greek, accent and pinyin layers.

## Tasks

### Task 1: Put a build live with `python -m compose_build.install` behind a backup of the old dict

- **Files:** src/compose_build/live.py, src/compose_build/install.py, tests/test_install.py
- **Action:**
  - **Where the live folder is (D-07):** the live folder is `Path.home() / "Library" / "KeyBindings"`. Resolve it at call time, inside the functions that use it. Never hold it in a module-level constant: a path captured at import time would point at the owner's real folder in a test that patches HOME after the import, and the first run would overwrite the real dict.
  - **The command (D-04):** `python -m compose_build.install FILE [FILE ...]`. It takes the same file list, in the same order, as the build, with the owner's file first. Its parser has only the positional files, with `nargs="+"`, and no `-o`, so the owner cannot point the build at the live path. argparse puts every token after `--` into that list, so `install a.yaml -- -o /x` would hand `-o /x` to the build, which would write to `/x` while install put a stale `build/` dict live. After parsing, install refuses any file argument that starts with `-` as a usage error (`parser.error`, exit 2), before the build runs and before anything is written (plan review finding, 2026-12-08). The module ends with the same `if __name__ == "__main__": sys.exit(main())` entry as `__main__.py`.
  - **Build first (D-01):** call the existing `compose_build.__main__.main` with the file paths only, never with `-o`, so the build writes its default output, `REPO_ROOT / "build" / "DefaultKeyBinding.dict"`. Read `REPO_ROOT` from the `compose_build.__main__` module at call time, not from a copy taken at import, so a test's patch of `cli.REPO_ROOT` is honored. If `main` returns non-zero, install returns that code and touches nothing under the live folder. The build has already printed its problems.
  - **Backup before replace (D-02, D-06):** if the live dict exists, copy its bytes to `backups/DefaultKeyBinding-YYYYMMDD-HHMMSS.dict` under the live folder, named by local time. Create `backups/` only when there is a live dict to save. The backup must be complete under its final name before the live dict is touched. Never let a partial file carry a backup name, because restore would pick it as the newest.
  - **How the backup is written (planner's call):** write the bytes to a temporary file in `backups/` whose name does not match the backup pattern. Then put it in place under the final name with an operation that fails if the name already exists, such as a hard link (`os.link`). Then remove the temporary file, on every path, including failure.
  - **Never overwrite:** if the final name already exists, install stops with a non-zero exit before touching the live dict. Task 4 replaces that stop with the `-2` suffix.
  - **The clock:** take the local time through one module-level name that the tests can monkeypatch. This is the planner's choice for the same-second test under the CONTEXT flagged assumption. It is preferred over a timestamp argument because D-04 gives install no options.
  - **The replace (D-06):** put the new dict live in one step. Write the built dict's bytes to a temporary file in the live folder, whose name is not `DefaultKeyBinding.dict`, then `os.replace` it over `DefaultKeyBinding.dict`. Remove the temporary file if any step fails. Create the live folder if it is missing.
  - **Bytes, not text:** the replace copies bytes. Do not route it through `_write_atomic`, which writes text. The backup also copies bytes, because a backup must be byte-identical to whatever was live.
  - **Output (D-08):** on success, print the backup's full path to stdout, and a reminder that apps must be quit and reopened to see the change.
  - **No `plutil -lint` (planner's call under the CONTEXT flagged assumption):** install adds no lint step. The build's own tests already lint every built dict (`tests/test_build.py`, `tests/test_mappings.py`). Only a successful build reaches the live folder.
  - **The test module:** create `tests/test_install.py` with an autouse fixture. It sets HOME to a scratch folder under `tmp_path` with `monkeypatch.setenv` and patches `cli.REPO_ROOT` to a scratch folder, so no test in the module can reach the real live folder or the repo's `build/` by omission. Call install's `main` in-process with `capsys`.
- **Verify:**
  - `.venv/bin/pytest tests/test_install.py` passes, and so does the full `.venv/bin/pytest`.
  - Testing scope: the outcome is AC1. One test seeds the scratch live dict with known bytes and installs the repo's `mappings.yaml`, found through the test file's location as `tests/test_mappings.py` does. It asserts exit 0, a live dict byte-identical to the patched `REPO_ROOT/build/DefaultKeyBinding.dict`, and exactly one file in `backups/`. That file's name must match `DefaultKeyBinding-\d{8}-\d{6}\.dict` and its bytes must match the seeded dict. stdout must name that path and mention restarting.
  - One subprocess test runs `sys.executable -m compose_build.install <file> -o <path>` with `HOME` set to a scratch folder in its environment. It must exit 2 and create nothing under the scratch HOME. This proves the `-m` entry exists and that install accepts no `-o`. An in-process `main` test cannot see a missing entry point.
  - One in-process test calls install's `main` with `[<file>, "--", "-o", <scratch path>]`. It must exit 2, leave `<scratch path>` absent, leave the patched `REPO_ROOT/build/` without a new dict, and create nothing under the scratch HOME. This fails if the `--` tokens reach the build.
  - Testing stops there. The refused build, the empty case, the same-second case and replace failure each have their own task.

### Task 2: Leave the live dict and backups untouched when the build is refused

- **Files:** src/compose_build/install.py, tests/test_install.py
- **Action:** pin D-01's refusal path. A refused build makes install exit non-zero, and the live dict and every backup keep their names and bytes. This holds even though the build's `_remove_output` deletes the repo's default output on refusal, because install never gives the build the live path. Task 1 already returns before the live folder is touched. Change `install.py` here only if the test below shows a gap, such as a backup written before the build ran. Leave `src/compose_build/__main__.py` and its `-o` guard as they are.
- **Verify:**
  - `.venv/bin/pytest tests/test_install.py` passes.
  - Testing scope: the outcome is AC3. One test seeds the scratch folder with a live dict and one backup file of known bytes. It installs an owner file written with `write_yaml` that repeats a sequence (`tm: ™` twice), and asserts a non-zero exit. Afterwards the live dict's bytes are unchanged, and `backups/` holds the same names with the same bytes.
  - AC3's `-o` clause is already covered by `test_live_keybindings_folder_is_a_usage_error` and `test_live_folder_guard_ignores_case` in `tests/test_build.py`. Add no test for it.
  - Testing stops there.

### Task 3: Install with no live dict writes it and makes no backup

- **Files:** src/compose_build/install.py, tests/test_install.py
- **Action:** implement D-05's install half. When there is no live dict, install writes the live dict, creating `~/Library/KeyBindings/` if needed. It creates no backup and no `backups/` folder. In place of the backup path, it prints that there was no live dict to back up, followed by the same restart reminder (D-08).
- **Verify:**
  - `.venv/bin/pytest tests/test_install.py` passes.
  - Testing scope: the outcome is AC4's first clause. One test installs into an empty scratch HOME. It asserts exit 0, a live dict byte-identical to the build output, no `backups/` folder, and stdout saying there was no live dict.
  - Testing stops there.

### Task 4: Give a same-second backup the next free suffix

- **Files:** src/compose_build/live.py, src/compose_build/install.py, tests/test_install.py
- **Action:** implement D-02's collision rule in place of Task 1's stop. When `DefaultKeyBinding-YYYYMMDD-HHMMSS.dict` already exists, the backup goes to `DefaultKeyBinding-YYYYMMDD-HHMMSS-2.dict`, then `-3`, and so on. Use the first name the exclusive placement accepts. Keep the placement exclusive (fails if the name exists), so no backup is ever overwritten, even by an install running at the same moment. Backups are never deleted.
- **Verify:**
  - `.venv/bin/pytest tests/test_install.py` passes.
  - Testing scope: the outcome is AC4's third clause. One test fixes install's clock to a single local time through the module-level seam from Task 1. It seeds dict A as live and installs build B, then installs build C, with C's mapping file different from B's. Afterwards `backups/` holds exactly `DefaultKeyBinding-<stamp>.dict` with A's bytes and `DefaultKeyBinding-<stamp>-2.dict` with B's bytes, and the live dict is C.
  - Testing stops there. A third same-second install follows the same loop and needs no test of its own.

### Task 5: Put the newest backup back with `python -m compose_build.restore`

- **Files:** src/compose_build/live.py, src/compose_build/restore.py, tests/test_restore.py
- **Action:**
  - **The command (D-04):** `python -m compose_build.restore`, with no arguments. The module ends with the same `if __name__ == "__main__"` entry as `__main__.py`. Resolve the live folder at call time, as in Task 1.
  - **Choosing the backup (D-03):** consider only files in `backups/` whose names match D-02's pattern: `DefaultKeyBinding-` + 8 digits + `-` + 6 digits, an optional `-` + digits suffix, and `.dict`. Ignore every other entry, such as `.DS_Store` or a leftover temporary file. Newest means the latest timestamp, and then the highest suffix compared as a number. A name without a suffix ranks as suffix 1, so `-10` beats `-9` and `-2` beats no suffix.
  - **The restore (D-03, D-06):** copy that backup's bytes over the live dict with the shared one-step replace from Task 1. Never rename or move the backup itself, because that would delete it. Do not save the live dict being replaced, so a second restore gives the same result.
  - **Output (D-08):** print the full path of the backup put back, and the same restart reminder as install.
- **Verify:**
  - `.venv/bin/pytest tests/test_restore.py` passes.
  - Testing scope: create `tests/test_restore.py` with the same autouse HOME and `cli.REPO_ROOT` scratch fixture as `tests/test_install.py`. The outcomes are AC2 and the D-03 ordering.
  - One test seeds an earlier dict, installs `mappings.yaml` through install's `main`, then runs restore twice. After each restore, assert exit 0, a live dict byte-identical to the one backup, and an unchanged `backups/` listing with the same bytes.
  - One test seeds `backups/` with hand-written files: an earlier day with suffix `-11`, a later stamp with no suffix, `-2`, `-9` and `-10` on that later stamp, and a `.DS_Store`. Each file holds distinct bytes. Assert the live dict gets the later stamp's `-10` file's bytes and stdout names that file. The earlier day's `-11` makes an implementation that ranks suffix before timestamp fail.
  - Testing stops there. These two tests pin timestamp order, numeric suffix order and the pattern filter; further permutations add nothing.

### Task 6: Restore with no backup refuses and leaves the live dict alone

- **Files:** src/compose_build/restore.py, tests/test_restore.py
- **Action:** implement D-05's restore half. When there is no matching backup, restore prints one line to stderr saying there is no backup to restore and exits non-zero. It leaves the live dict byte-identical, and it creates neither `backups/` nor the live folder. This covers a missing `backups/` folder, an empty one, and one holding only non-matching names.
- **Verify:**
  - `.venv/bin/pytest tests/test_restore.py` passes.
  - Testing scope: the outcome is AC4's second clause. One in-process test seeds a live dict and no `backups/` folder. It asserts a non-zero exit, a single stderr line and unchanged live bytes.
  - One subprocess test runs `sys.executable -m compose_build.restore` with `HOME` set to an empty scratch folder in its environment. It asserts a non-zero exit, stderr that is exactly the one no-backup line (no traceback), and nothing created under that HOME. This proves the `-m` entry exists and runs restore's own code.
  - Testing stops there.

### Task 7: Prove a failed replace leaves the old live dict whole

- **Files:** src/compose_build/live.py, tests/test_install.py
- **Action:** pin D-06 on the shared replace step that both commands use. When the step that moves the new dict over the live one fails, the live dict is still the complete old dict, the temporary file is removed, and the error propagates as a non-zero exit or exception, never a silent success. Change `live.py` here only if the test shows a gap.
- **Verify:**
  - `.venv/bin/pytest tests/test_install.py` passes.
  - Testing scope: one test seeds a live dict and monkeypatches `os.replace` with a fake. The fake raises `OSError` only when its destination is the live `DefaultKeyBinding.dict` and delegates to the real `os.replace` otherwise. It must be selective because `_write_atomic` in `src/compose_build/__main__.py` also calls `os.replace` through the same `os` module, so a blanket patch would fail the build before install reached its own replace.
  - Install must fail. The live dict's bytes must be unchanged, and the live folder must hold only `DefaultKeyBinding.dict` and `backups/`. The backup must exist with the seeded bytes, which proves the failure came after the build and the backup. Restore shares the step, so one check covers both commands.
  - Then run the gate: `.venv/bin/pytest --cov=src --cov-branch --cov-report=json && node .github/cadence/coverage-report-check.mjs --format python --report coverage.json`. It must pass at 85% lines and 85% branches (AC6). If it falls short, measure first and add only meaningful tests for the uncovered behavior.
  - Testing stops there.

## Notes

- **The executor never runs a real install or restore.** Every hand-run command carries `HOME=<scratch>` (D-07). The only real install is the owner's, for AC5.
- **`~` ignores a `HOME=` prefix.** In `HOME=<scratch> cmd ~/x`, the shell expands `~` from its own HOME before the assignment applies, so the argument names the owner's real folder. Never write `~` in an argument of a scratch-HOME command. Spell out the scratch path instead. CONTEXT's AC3 wording (`-o ~/Library/KeyBindings/...`) carries this hazard, which is why truth 3 leaves that clause to the existing tests.
- **The backup ships with the first live replace (Task 1).** No commit holds an install that replaces the live dict without saving it first (INST-01).
- **AC5 and D-09:** these are carried by the "Must be true" item tagged human-verify, which /cad-verify presents to the owner as a human check. The owner installs, restarts TextEdit and types `§tm`, `§^2` and `§~n`. /cad-verify writes the result in `.planning/phases/3/UAT.md`. No executor task writes UAT.md, and no task touches the real `~/Library/KeyBindings`.
- **Recalled Phase 1 UAT finding (`.planning/phases/1/UAT.md`, phase 1):** the case-sensitive `-o` guard is already fixed. `_inside` in `src/compose_build/__main__.py` folds case, and `test_live_folder_guard_ignores_case` pins it. Install also never passes `-o`, so this plan needs no task for it.
- **Running install by hand:** `HOME=<scratch> .venv/bin/python -m compose_build.install mappings.yaml` writes the repo's git-ignored `build/DefaultKeyBinding.dict`, exactly as the build command does. A refused install removes that file through the build's existing `_remove_output`.
- **Plan shape:** one plan, as CONTEXT directs. Every task shares `install.py`, `live.py` or the test modules, so there is no independent slice.
