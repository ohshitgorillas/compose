# Task plan: emoji-cheat-sheet

On the owner's request (2026-12-15): a printed cheat sheet for the emoji, which the two existing sheets leave out.

## Task 1: the generator and the sheet

- **Files:** src/compose_build/emoji.py, docs/emoji.html, tests/test_emoji.py
- **Action:** `python -m compose_build.emoji` reads the emoji section of mappings.yaml (everything after its last `# emoji` comment, grouped by the comments under it) and writes docs/emoji.html, one letter page in the style of docs/cheatsheet.html. A trailing space in a sequence prints as `␣`. The sheet is generated, not hand-kept, because the owner changes emoji names often; one command brings it up to date.
- **Verify:** The sheet shows every emoji-section sequence of mappings.yaml with its emoji and nothing else, checked against the file as the reader reads it; the committed sheet is what the generator writes now; a file with no emoji section, or one the reader rejects, is refused and nothing is written. Testing scope: those four outcomes, and stop. Chrome prints the sheet to exactly one page. `pytest --cov=src --cov-branch` passes with coverage at or above 85%.

## Task 2: README and records

- **Files:** README.md, .planning/PROJECT.md
- **Action:** README names the third sheet and its command; PROJECT.md gains the validated line.
- **Verify:** `grep -n "emoji.html" README.md .planning/PROJECT.md` shows both.

## Outcome

- Shipped as planned: `python -m compose_build.emoji` writes docs/emoji.html, 86 emoji in seven groups on one page; Chrome prints it to one page.
- Commits: 1629230 c20e5f3 (README and records; generator, sheet and tests).
- 81 tests pass; coverage 96.94% lines, 90.98% branches. No deviations.
