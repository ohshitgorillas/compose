# Task: drop-letter-first-tilde

## What shipped

- Removed the letter-first n~ and N~ from mappings.yaml (owner's decision); ñ Ñ stay on ~n ~N. Tests updated (the nested-escape check now uses =~); 72 tests pass. PROJECT.md validated list updated.

## Commits

| Task | Commit | Description |
| --- | --- | --- |
| 1 | fe336761dd5b984025daec2d7094cbc8c88dd3c6 | feat: drop the letter-first n~ and N~ |
| 1 | 59e4b19023d934b0e52fe1799e21e3f569431472 | docs: record n~ and N~ leaving |

## Files

### Task 1: drop-letter-first-tilde

- **Files:** .planning/PROJECT.md, mappings.yaml, tests/test_key_events.py, tests/test_mappings.py
