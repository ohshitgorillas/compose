# Task: drop-leftover-mapping-tests

## What shipped

- Deleted three tests from tests/test_mappings.py that named single sequences of the owner's file, on the owner's decision: test_keys_stay_as_typed (the same reader behavior is proven in tests/test_build.py), test_blank_values_have_real_characters (a one-time v1.0 repair, still guarded for the whole file by the private-use-character test) and test_clashing_emoji_are_gone_and_short_names_work (it forbade restoring an attic emoji, which attic.yaml says is allowed). 76 tests pass; coverage is unchanged at 96.77% lines and 90.57% branches.

## Commits

| Task | Commit | Description |
| --- | --- | --- |
| 1 | d11c4d3d7eb54c93d3a6a2cf29ce8a3278d3e595 | test: drop three leftover tests that pin single owner sequences |

## Files

### Task 1: drop-leftover-mapping-tests

- **Files:** tests/test_mappings.py
