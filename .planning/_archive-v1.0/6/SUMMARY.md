---
phase: 6
status: complete
completed: 2026-12-09
---

# Phase 6: Pinyin tones - Summary

A generated `pinyin.yaml` layer of 48 two-key pinyin tone letters (`_` macron, `'` acute, `v` caron, `` ` `` grave over a e i o u and `v`/`V` for ü/Ü), loaded below `accents.yaml` and pinned by build and key-event tests.

## What shipped

- Generator for the pinyin layer, composing each letter from Unicode data - `src/compose_build/pinyin.py`
- The generated, committed layer of 48 tone letters - `pinyin.yaml`
- Generator tests (output equals the committed file, rerun is byte-identical) - `tests/test_pinyin.py`
- Three-file layered build pin (16 merge notes, 285 sequences, the 253 two-file values kept) - `tests/test_mappings.py`
- Key-event check moved to the three-file build, typing the pinyin leads - `tests/test_key_events.py`

## Commits

| Plan | Task | Commit | Description |
|---|---|---|---|
| 1 | 1 | d6f7c43 | Generate `pinyin.yaml` tone letters from Unicode data |
| 1 | 2 | 26e927e | Pin the three-file layered build with pinyin |
| 1 | 3 | 8deca84 | Type the pinyin leads through the key-event probe |

## Deviations

None - plans executed as written.

## Open items

- AC6, typing `nǐ hǎo` and `lǚ` in a restarted TextEdit after installing the three files, is a human-verify check left to `/cad-verify`; it is optional under the owner's decision carried in CONTEXT D-08.

## Goal check

The three commits plausibly deliver the goal. `pinyin.yaml` maps every tone letter to two keys after the lead, with `v` as the caron lead and `v` as the ü base: `"_v": ǖ` (pinyin.yaml:11), `"'v": ǘ` (pinyin.yaml:24), `"vv": ǚ` (pinyin.yaml:37), `` "`v": ǜ `` (pinyin.yaml:50). The executor's report records the three-file build exiting 0 with 16 merge notes and nothing dropped, the two-file build still clean, the key-event check passing through the three files (8deca84), and the full suite at 72 passed with 96.67% line and 90.63% branch coverage. The one thing not yet shown is the live typing check in TextEdit (AC6), which is optional and belongs to verification.

complete locally, not CI-verified
