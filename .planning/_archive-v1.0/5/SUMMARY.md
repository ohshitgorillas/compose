---
phase: 5
status: complete
completed: 2026-12-08
---

# Phase 5: European accents - Summary

Spanish, German and French letters are now a mark lead then the letter (`§'e` é, `§~n` ñ, `§"Y` Ÿ), generated from Unicode data into a committed `accents.yaml` layered under `mappings.yaml`, with modifier characters in dict keys backslash-escaped so `^` and `~` leads fire.

## What shipped

- Key escaping: every `^ ~ $ @ # \` in a dict key is written with a backslash before it, at every level, and values are left alone - `src/compose_build/emit.py`
- Accent generator: 44 entries (42 letters plus `??` ¿ and `!!` ¡) composed by NFC from Unicode data, rerun byte-identical - `src/compose_build/accents.py`, `accents.yaml`
- `~n` and `~N` moved out of the owner's file (211 -> 209 sequences) - `mappings.yaml`
- Layered-build pin: 253 sequences, carried-over values unchanged, raw escaped keys and no bare `^`/`~` - `tests/test_mappings.py`
- AppKit key-event probe typing the 15 AC4 sequences and a sentinel through a scratch `CFFIXED_USER_HOME` - `tests/key_probe.swift`, `tests/conftest.py`, `tests/test_key_events.py`

## Commits

| Plan | Task | Commit | Description |
|---|---|---|---|
| 1 | 1 | 26e9254 | Backslash-escape modifier characters in dict keys |
| 1 | 2 | 3201364 | Type escaped leads through an AppKit key-event probe |
| 1 | 3 | 2d1fd43 | Generate accents.yaml from Unicode data |
| 1 | 4 | f4b4bb4 | Move `~n` and `~N` from mappings.yaml to accents.yaml |
| 1 | 5 | 9ed5584 | Pin the layered build of mappings.yaml and accents.yaml |
| 1 | 6 | 5454b61 | Type the accent leads through the key-event probe |

## Deviations

None - plans executed as written.

## Open items

- The human-verify check (typing `§'e`, `§"U`, `§,c`, `§^o`, `§~n` in a restarted TextEdit after install) is optional by the owner's decision carried in CONTEXT D-09; /cad-verify records it `skipped`.

## Goal check

The commits plausibly deliver the goal. The layered build `python -m compose_build mappings.yaml accents.yaml` exits 0 with 0 bytes of stderr and yields 253 sequences, with `§'e` é, `§\~n` ñ, `§??` ¿, `§!!` ¡ and `§"Y` Ÿ (direct run, plutil JSON walk). "Generated from Unicode data" holds: rerunning `python -m compose_build.accents` left `accents.yaml` byte-identical (`cmp` exit 0). That the `^` and `~` leads actually fire is evidenced by the probe test in 5454b61, and the executor reports that reverting the escape made `^2`, `~=`, `=~` and `n~` type wrongly (report task 2), so the probe can fail. The final suite ran 67 passed with 96.75% line and 91.30% branch coverage over `src/` (executor report, task 6). These are the executor's figures; I did not rerun the suite. Nothing in the goal looks missing. Typing in a real app after install was not done, and is optional per D-09.

complete locally, not CI-verified
