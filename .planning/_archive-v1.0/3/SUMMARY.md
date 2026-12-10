---
phase: 3
status: complete
completed: 2026-12-08
---

# Phase 3: Safe install - Summary

`python -m compose_build.install mappings.yaml` now builds the dict, saves the live `~/Library/KeyBindings/DefaultKeyBinding.dict` to a timestamped file in `backups/` and puts the new dict live in one step. `python -m compose_build.restore` puts the newest backup back. Both commands print what they did and remind you to restart apps.

## What shipped

- Code shared by install and restore: the live folder, found from `Path.home()` on each call; backup names `DefaultKeyBinding-<YYYYMMDD-HHMMSS>[-N].dict`, made with `os.link` so an existing backup is never overwritten; choosing the newest backup; and a one-step replace through a temporary file and `os.replace` - `src/compose_build/live.py`
- The install command. It calls the build's `main` and stops if the build fails, refuses file names that start with `-`, makes no backup when there is no live dict and says so, and its clock seam is `install.now` - `src/compose_build/install.py`
- The restore command. It puts back the newest backup, keeps every backup, and gives the same result when run twice. With no backup it prints one line to stderr and exits 1 - `src/compose_build/restore.py`
- Tests run against a throwaway HOME, including two installs in the same second and a failed replace - `tests/test_install.py`, `tests/test_restore.py`

## Commits

| Plan | Task | Commit | Description |
|---|---|---|---|
| 1 | 1 | 52b6349 | Install puts a build live behind a backup of the old dict |
| 1 | 2 | 0d3dde4 | A refused build leaves the live dict and backups untouched (test) |
| 1 | 3 | 4f62c37 | Install with no live dict says so and makes no backup |
| 1 | 4 | 6ce6768 | A same-second backup takes the next free suffix |
| 1 | 5 | d91d4e9 | Restore puts the newest backup back |
| 1 | 6 | 2a6e5dc | Restore with no backup refuses and leaves the live dict |
| 1 | 7 | 1d214fa | A failed replace leaves the old live dict whole (test) |

## Deviations

None - plans executed as written.

## Open items

- AC5 needs you: install for real on this Mac, restart TextEdit, type `§tm` and check you get ™. Also note what `§^2` and `§~n` produce, which Phase 5 needs when it picks its lead. This happens in `/cad-verify 3`'s UAT.

## Goal check

The seven commits deliver the goal for everything that can be checked without you. Run in a throwaway HOME with `OLD` as the live dict, install exited 0 and printed the backup path and `Quit and reopen apps to see the change.` (`install.py:38,42`). Afterward the live dict matched `build/DefaultKeyBinding.dict` byte for byte (`cmp`), and `backups/` held one `DefaultKeyBinding-20261208-011045.dict`. Restore then exited 0 and named that backup, and the live dict read `OLD` again. No temporary file was left in the live folder (checked directly). A failed build returns before anything live is touched (`install.py:28-30`). The replace removes its temporary file on any failure (`live.py:74-76`), and a backup name that already exists moves on to the next suffix (`live.py:40-46`). The report records 60 tests passing, with 96.69% line and 91.86% branch coverage over `src/`, above the 85% floor. This step did not rerun those figures. The one criterion not met yet is AC5, the real install and typing `§tm` in TextEdit, which needs you and is in UAT.

complete locally, not CI-verified
