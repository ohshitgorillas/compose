# Task: tests-follow-mappings

## What shipped

- The owner renamed two sequences in mappings.yaml on GitHub (inc to diff, 0-0 to B)), which failed three tests that compared the built dict with a list of the owner's sequences kept inside tests/test_mappings.py. Those tests now read mappings.yaml and hold the build to it, so the owner can rename a sequence without touching a test; the hand-written accent and pinyin tables still pin the generated layers. docs/cheatsheet.html shows diff in place of inc. All 79 tests pass and coverage is 96.77% lines, 90.57% branches. The owner decided against a mapping for typing the Compose key twice, so mappings.yaml was not changed.

## Commits

| Task | Commit | Description |
| --- | --- | --- |
| 1 | dc0504c5ee44a5de841bc7db35ba6db6745fb7e6 | test: hold the build to mappings.yaml as written, not to a copy in the tests |
| 1 | c6d74d652de53835695f897969664d5fe67fe852 | docs: cheat sheet shows diff for the change-in symbol |

## Files

### Task 1: tests-follow-mappings

- **Files:** docs/cheatsheet.html, tests/test_mappings.py
