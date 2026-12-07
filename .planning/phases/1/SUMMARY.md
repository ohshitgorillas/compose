---
phase: 1
status: complete
completed: 2026-12-07
---

# Phase 1: Conflict-checked build - Summary

`python -m compose_build OWNER [LOWER ...] [-o PATH]` builds `DefaultKeyBinding.dict` from ordered YAML mapping files read as typed, and refuses the build (no file left at the output path) on any conflict inside the owner's file, while lower-file conflicts are resolved by precedence and reported.

## What shipped

- Installable `compose_build` package with a Python 3.13 `.venv` and `[test]` extras - `pyproject.toml`, `.gitignore`
- Reader that keeps every key and value as typed (`No`, `00`, `13`, `on`, `yes` stay text) and reports malformed input with file and line - `src/compose_build/reader.py`
- Owner-file duplicate and prefix-shadow detection, and lower-layer precedence resolution with drops reported - `src/compose_build/conflicts.py`
- Dict emitter with exact quoting of `"`, `\`, `}` and `": `, written atomically - `src/compose_build/emit.py`, `src/compose_build/__main__.py`
- Tests pinning the baseline's duplicate `chi` and its ten shadowed pairs, layers, malformed input and emitted values through `plutil` - `tests/`, fixture `tests/fixtures/mappings-27ab56b.yaml`
- CI test job with the coverage gate - `.github/workflows/test.yml`, `.github/cadence/coverage-report-check.mjs`

## Commits

| Plan | Task | Commit | Description |
|---|---|---|---|
| 1 | 1 | 6c87403 | Installable project, venv ignores |
| 1 | 2 | b5537a2 | Build the dict end to end from files read as typed |
| 1 | 3 | b8ae198 | CI test job enforcing the coverage gate |
| 1 | 4 | a9ba849 | Refuse the build on conflicts inside the owner's file |
| 1 | 5 | b0a886e | Owner's file wins over every lower file |
| 1 | 6 | 0657bb1 | Resolve conflicts between lower files by precedence |
| 1 | 7 | 723e59d | Report malformed input with file and line, refuse the build |
| 1 | 8 | b46e95f | Pin exact keys, values, emoji and order in the written dict |

## Deviations

None - plans executed as written.

## Open items

The `risk_surface` review of `b89c07c..b46e95f` raised four findings, all confirmed by reproduction, none at blocker or high (gate passed; `records/REVIEW-risk_surface-b89c07c-b46e95f.md`, `records/ADJUDICATION-risk_surface-b89c07c-b46e95f.json`). They could not be filed: the repository has no forge configured (`git.forge_provider`, `git.forge_repo` unset).

- [medium] `src/compose_build/__main__.py:30` - the `~/Library/KeyBindings` guard on `-o` compares paths case-sensitively; on case-insensitive APFS `-o ~/library/keybindings/DefaultKeyBinding.dict` gets past it, and a refused build then unlinks the live dict (reproduced against a scratch HOME). Fix: compare case-folded paths or `os.stat` identity of the parent directory.
- [medium] `src/compose_build/conflicts.py:16` - two identical keys on one line (flow mapping `{a: x, a: y}`) are not reported as a duplicate; `build_tree` raises an uncaught `CollisionError` and an earlier dict at the output path stays.
- [medium] `src/compose_build/reader.py:42` - a file that is not UTF-8 (`UnicodeDecodeError`) or a YAML escape that yields surrogates (`"😂"`) ends in a traceback rather than a file:line problem, and an earlier dict at the output path stays.
- [low] `src/compose_build/reader.py:58` - an empty key `""` is not rejected when it is the only kept entry; `build_tree` raises an uncaught `CollisionError`.
- A mapping-file path that does not exist ends in a `FileNotFoundError` traceback rather than a one-line error (executor's open item; no criterion names it).
- Task 7's empty-file, multi-document and tagged-key paths are implemented but untested (executor's report note).

## Goal check

The commits plausibly deliver the goal. One command builds the dict from ordered files (`b5537a2`; the executor's post-suite probe wrote `build/DefaultKeyBinding.dict` from a scratch cwd and it passed `plutil -lint`). Keys are read as typed (`b5537a2`, `tests/test_build.py`). Owner conflicts refuse the build and lower conflicts are resolved and reported (`a9ba849`, `b0a886e`, `0657bb1`). On today's `mappings.yaml` the build exits 1 with 13 problems and leaves `build/` empty (executor probe). `.venv/bin/python -m pytest -q` gives 32 passed, and the coverage gate reports lines 95.68% and branches 93.55% (report, Suite row). The one way the goal is not fully met: "reports or refuses every conflict" fails for two identical keys on one line, which crashes instead of refusing, and three other malformed inputs crash instead of being reported (open items above). The guard that keeps `-o` away from the live dict can be bypassed by changing the path's capitalization.

complete locally, not CI-verified
