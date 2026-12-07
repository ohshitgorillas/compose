---
phase: 1
plan: 1
requirements:
  - BLD-01
  - BLD-02
  - BLD-03
  - BLD-04
files:
  - pyproject.toml
  - .gitignore
  - src/compose_build/__init__.py
  - src/compose_build/__main__.py
  - src/compose_build/reader.py
  - src/compose_build/emit.py
  - src/compose_build/conflicts.py
  - tests/conftest.py
  - tests/test_build.py
  - tests/test_owner_conflicts.py
  - tests/test_layers.py
  - tests/test_malformed.py
  - tests/test_emit.py
  - tests/fixtures/mappings-27ab56b.yaml
  - .github/cadence/coverage-report-check.mjs
  - .github/workflows/test.yml
---

# Phase 1: Conflict-checked build - Plan 1: Conflict-checked build

## Goal

One command builds the key-binding dict from ordered mapping files, reads keys as typed, and reports or refuses every conflict instead of losing it.

## Must be true when done

- Running `.venv/bin/python -m compose_build <owner file> [<lower file> ...]` from any working directory writes `build/DefaultKeyBinding.dict` inside the repo (or the path given with `-o`), and `plutil -lint` passes on it.
- A file with `No: №`, `00: ‰`, `13: ⅓`, `on: a` and `yes: b` builds five separate sequences, each inserting its own character.
- An owner file with `win` above a lower file with `wine` and `win` builds a dict whose `win` inserts the owner's value and that has no `wine`, and the report names `win` and `wine`, each with the lower file's name. Two lower files that conflict only with each other still build, the higher one's entry wins, and the drop is reported.
- Building the baseline copy of `mappings.yaml` (commit 27ab56b) exits non-zero, leaves no file at the output path (a dict an earlier build left there is removed), and lists the duplicate `chi` and exactly the ten shadowed pairs bee→beer, chi→chili, mu→mushroom, oc→octo, or→orange, rain→rainbow, ss→ssh, sun→sunflower, up→upsilon, win→wine.
- Values containing `}`, `": `, `"` and `\` come back exactly as written through `plutil -convert json`.
- `pytest --cov=src --cov-branch --cov-report=json` passes and `node .github/cadence/coverage-report-check.mjs --format python --report coverage.json` reports at least 85% lines and 85% branches over `src/`.

## Context

- Locked: D-01 (every key and value read as text exactly as typed, YAML read at node level with implicit typing off), D-02 (first file is the owner's, every later file is a lower layer), D-03 (lower vs lower: higher layer wins, drops reported, same sequence and same character kept once as a merged duplicate), D-04 (no gen-compose merge or emit code; gen-compose is a layout reference only), D-05 (owner-file conflict: non-zero exit, every problem listed, no dict at the output path), D-06 (dict shape), D-07 (default output `build/DefaultKeyBinding.dict`, git-ignored, or a `-o` path; nothing written to `~/Library/KeyBindings/`), D-08 (malformed input reported with file and line), D-09 (`pyproject.toml`, own venv, `compose/` untouched), D-10 (criterion-3 fixture from commit 27ab56b).
- Reference only: `compose/lib/python3.13/site-packages/gencompose.py` (`data_to_mac_dict` shows the tree layout and leaf format; `key_nest`, `merge`, `read_paths` and the `re.sub` passes are the defects D-04 names and must not be copied or imported).
- Probe on 2026-12-06: `yaml.compose(..., Loader=yaml.BaseLoader)` on `mappings.yaml` returns one `MappingNode` with 200 `(key_node, value_node)` pairs, both `chi` nodes (lines 93 and 111), every plain scalar tagged `tag:yaml.org,2002:str` with its raw text in `.value`, explicit tags such as `!!int` kept in `.tag`, and `start_mark.line` giving the 0-based line.
- Out of scope: writing to `~/Library/KeyBindings/`, backup or restore (Phase 3); editing `mappings.yaml` (Phase 2); Greek, accent and pinyin layers (Phases 4-6).

## Tasks

### Task 1: Set up the project environment

- **Files:** pyproject.toml, .gitignore, src/compose_build/__init__.py
- **Action:** Make the repo an installable Python project with a `src/` layout whose package is `compose_build`, per D-09. `pyproject.toml` uses the setuptools build backend, declares `requires-python = ">=3.12"`, a runtime dependency on PyYAML, and a `test` optional-dependency extra holding pytest and pytest-cov. Declare no `[project.scripts]` entry: the one command is `python -m compose_build`, which keeps the packaging rule in the test policy (a script entry obliges the required job to build, install and launch an artifact) out of this phase. Configure pytest to collect from `tests/` and add no coverage configuration that narrows what `--cov=src` measures, because the report check compares the report against every tracked `src/**/*.py`. `src/compose_build/__init__.py` carries a one-line module docstring, so coverage.py lists it in the report. `.gitignore` ignores `.venv/`, `build/` (D-07), `coverage.json`, `.coverage`, `.pytest_cache/`, `__pycache__/` and `*.egg-info/`. Create the venv with `python3.13 -m venv .venv` (Homebrew 3.13, matching the CI job's Python 3.13 in Task 3) and install with `.venv/bin/python -m pip install -e '.[test]'`. Do not use `uv sync` or `uv run`, which write a `uv.lock` this plan does not declare. Leave the existing `compose/` venv and its `.gitignore` untouched (D-09).
- **Verify:** From the repo root, `python3.13 -m venv .venv && .venv/bin/python -m pip install -e '.[test]'` exits 0, and `.venv/bin/python --version` prints 3.13. `.venv/bin/python -c "import compose_build, yaml, pytest, pytest_cov; print(compose_build.__file__)"` prints a path ending in `src/compose_build/__init__.py`. `git check-ignore build/DefaultKeyBinding.dict .venv coverage.json .coverage` prints all four paths, one per line. `git status --porcelain --untracked-files=all` lists nothing under `.venv/`, `build/` or any `*.egg-info` directory. `git status --porcelain compose/` prints nothing. Testing scope: no tests in this task. The import and ignore checks are sufficient evidence, and testing stops there.

### Task 2: Build the dict end to end from files read as typed

- **Files:** src/compose_build/__main__.py, src/compose_build/reader.py, src/compose_build/emit.py, tests/conftest.py, tests/test_build.py
- **Action:** Make `python -m compose_build FILE [FILE ...] [-o PATH]` a working spine: read, build the tree, write. Conflict checks (Tasks 4-6), malformed-input reporting (Task 7) and escaping fidelity (Task 8) deepen this spine later.
  - **Reading (`reader.py`, D-01):** Read each file with `yaml.compose` and `yaml.BaseLoader`, never `yaml.load`, `safe_load` or any constructor. Even `BaseLoader`'s `load` collapses the repeated `chi`, and the YAML 1.1 resolver merges `No` with `00`. Walk the root `MappingNode`'s `(key_node, value_node)` pairs in document order and keep every pair, repeats included. For each pair, record the key's `.value` and the value's `.value` exactly as composed, the file path as given on the command line, and the 1-based line from the key node's `start_mark`.
  - **Tree building (`emit.py`, D-06):** Build gen-compose's correct output shape under a `"§"` root, with one character per nesting level and `("insertText:", "<value>")` leaves. Emit sequences in first-appearance order, files in command-line order and entries in file order. Write raw UTF-8 for non-ASCII, and write `^` and `~` as plain quoted keys. The builder takes a list of sequences that is already free of duplicates and prefixes. On input that breaks this, it raises an error naming the colliding sequence. It never overwrites or merges a node, because silent resolution is exactly gen-compose's defect (D-04), and resolution belongs to the conflict checks.
  - **Writing (`__main__.py`, D-07):** The ordered file list is positional, the owner's file first (D-02). `-o` takes an output path. Without `-o`, the build writes `build/DefaultKeyBinding.dict` under the repo root, never under the working directory (D-07). Resolve the root from the package's own location, `Path(__file__).resolve().parents[2]` for the editable `src/` install, and hold it in one module-level name the tests can patch. Create `build/` if it is missing. A `-o` path that resolves inside `~/Library/KeyBindings/` is a usage error, exit 2, before any file is read: D-07 keeps this phase out of that folder, and Task 4's refusal removes whatever sits at the output path. Write through a temporary file in the destination directory followed by `os.replace`, so the output path holds either a complete dict or nothing. On success, exit 0. Usage errors keep argparse's exit status 2. Do not import or call anything from `gencompose` (D-04).
  - **Tests:** Drive the command in-process (through `runpy.run_module("compose_build", run_name="__main__")` with `sys.argv` patched, or a function the package exposes), never through a subprocess, so pytest-cov measures it. `tests/conftest.py` holds the shared helpers: a YAML file writer into `tmp_path`, the in-process command runner, and a `plutil -convert json -o -` reader that returns the parsed dict.
- **Verify:** `.venv/bin/pytest tests/test_build.py` passes and covers the following.
  - AC1: a file with `No: №`, `00: ‰`, `13: ⅓`, `on: a` and `yes: b` builds with exit 0. The dict parsed by `plutil -convert json` has `§`→`N`→`o` = `["insertText:", "№"]`, `§`→`0`→`0` = ‰, `§`→`1`→`3` = ⅓, `§`→`o`→`n` = `a` and `§`→`y`→`e`→`s` = `b`, which is five distinct leaves.
  - Without `-o`, with the repo-root name patched to one `tmp_path` subfolder and the working directory set to another, the dict appears at `<patched root>/build/DefaultKeyBinding.dict`, `plutil -lint` reports it OK, and nothing appears under the working directory.
  - `-o ~/Library/KeyBindings/DefaultKeyBinding.dict` (with `HOME` patched to `tmp_path`) exits 2 and touches nothing there.
  - With `-o`, the dict appears at the given path.
  - Two files with disjoint sequences both appear in one dict.
  - The builder raises when given `ab` and `abc`.

  Testing scope: these six checks establish the spine. Escaping, conflicts and malformed input belong to later tasks, and testing stops there.

### Task 3: Add the CI test job that enforces the coverage gate

- **Files:** .github/cadence/coverage-report-check.mjs, .github/workflows/test.yml
- **Action:** Copy `/Users/atom/.claude/plugins/cache/cadence/cadence/4.3.0/cadence-core/templates/coverage-report-check.mjs` byte for byte to `.github/cadence/coverage-report-check.mjs`. This resolves the CONTEXT flagged assumption that the script is missing. Add a GitHub Actions workflow with one job whose id is `test` (`testing.required_jobs`). It runs on push and pull_request on a macOS runner, because the AC5 checks call `plutil`, which Linux runners lack. Its steps are:
  1. Check out the repo.
  2. Set up Python 3.13.
  3. Set up Node.
  4. Install with `python -m pip install -e '.[test]'`.
  5. Run the two accepted commands from `.github/cadence/coverage-policy.json` verbatim, in order: `pytest --cov=src --cov-branch --cov-report=json`, then `node .github/cadence/coverage-report-check.mjs --format python --report coverage.json`.

  Do not alter, reword or wrap those commands, and do not change any threshold, include or exclude in `coverage-policy.json`. The test policy forbids a plan from changing them.
- **Verify:** `cmp` between the template and `.github/cadence/coverage-report-check.mjs` exits 0. `grep -F` finds each of the two accepted command strings in `.github/workflows/test.yml`. `.venv/bin/python -c "import yaml; d=yaml.safe_load(open('.github/workflows/test.yml')); print(d['jobs']['test']['runs-on'])"` prints a `macos-` runner label. From the repo root, `.venv/bin/pytest --cov=src --cov-branch --cov-report=json` exits 0 and `node .github/cadence/coverage-report-check.mjs --format python --report coverage.json` exits 0, printing lines and branches at or above 85 with no "absent from the report" line. The report check reads tracked files through `git ls-files`, so Tasks 1-2 must be committed first. A shortfall here is closed with meaningful tests of the Task 2 behavior, never by lowering thresholds. The workflow cannot run until a forge is configured (`git.forge_provider` is unset), so `test-policy check` is not used as evidence. The local run of both commands is sufficient.

### Task 4: Refuse the build on conflicts inside the owner's file

- **Files:** src/compose_build/conflicts.py, src/compose_build/__main__.py, tests/test_owner_conflicts.py, tests/fixtures/mappings-27ab56b.yaml
- **Action:** Implement D-05 and BLD-04, and BLD-02 within the owner's file. Before anything is written, find every problem among the first file's entries.
  - **Duplicates:** every sequence that occurs more than once is a duplicate, whether or not the values match, and each occurrence is reported with its line.
  - **Shadows:** every ordered pair where one sequence is a proper prefix of another is a shadow, reported as shorter→longer with both lines. Find all pairs, not only adjacent ones: `a` shadows both `ab` and `abc`.
  - **On problems:** print every problem to standard error, with the file name and line on each line. Exit 1. Check before the temporary file is opened, so a refusal never creates a partial or empty file. Then remove any file already at the output path, whether that is the default or `-o`, with `os.unlink` (a symlink is removed, never its target), so a dict from an earlier successful build cannot outlive a refused one (D-05, AC3: no file at the output path). A directory at the output path is reported and left alone.
  - **Fixture (D-10):** create `tests/fixtures/mappings-27ab56b.yaml` with `git show 27ab56b:mappings.yaml > tests/fixtures/mappings-27ab56b.yaml`, never by retyping, because the file holds private-use characters and trailing spaces that must survive byte for byte.
- **Verify:** `git show 27ab56b:mappings.yaml | cmp - tests/fixtures/mappings-27ab56b.yaml` exits 0. `.venv/bin/pytest tests/test_owner_conflicts.py` passes and covers the following.
  - AC3: building the fixture with `-o` pointing at a `tmp_path` file exits 1, and that path does not exist afterwards, both when it was absent and when a dict from an earlier successful build was already there. The reported duplicates are exactly `{chi}`, and the reported shadow pairs are exactly the set {bee→beer, chi→chili, mu→mushroom, oc→octo, or→orange, rain→rainbow, ss→ssh, sun→sunflower, up→upsilon, win→wine}, with no other pair.
  - A duplicate with the same value in both places is still refused.
  - A non-adjacent prefix (`a`, `abc`, no `ab`) is reported.
  - Without `-o` (repo-root name patched to `tmp_path`), a clean build followed by a refused build leaves no `build/DefaultKeyBinding.dict`.
  - A conflict-free owner file still builds with exit 0.

  Testing scope (strong area: conflict detection): these checks catch a missed non-adjacent shadow, a collapsed repeat and a partial write. The full suite and both coverage-gate commands still pass, and testing stops there.

### Task 5: Let the owner's file win over every lower file

- **Files:** src/compose_build/conflicts.py, src/compose_build/__main__.py, tests/test_layers.py
- **Action:** Implement BLD-03 and D-02. Every lower-file entry that conflicts with an owner entry is dropped from the build: the same sequence (any value), a sequence that is a proper prefix of an owner sequence, or one that an owner sequence is a proper prefix of. Each drop is reported on standard error with the dropped sequence, its file name and line, and the owner sequence it conflicts with. The build then writes the dict from the remaining entries and exits 0, unless Task 4's owner-file problems refuse it. In that case the drops are still listed beside the owner problems. Lower files that conflict only with each other are Task 6's concern. This task does not resolve them.
- **Verify:** `.venv/bin/pytest tests/test_layers.py` passes and covers the following.
  - AC2: an owner file with `win: ✌` and a lower file with `wine: 🍷` and `win: x` build with exit 0. The plutil-parsed dict has `§`→`w`→`i`→`n` = `["insertText:", "✌"]` and no `e` under it. The report names `win` and `wine`, each with the lower file's name.
  - A lower entry that is shorter than an owner entry (owner `abc`, lower `ab`) is dropped and reported.
  - An unrelated lower entry is kept in the dict.
  - With a conflicting owner file, the report lists both the owner problems and the lower drops, and exit is 1.

  Testing scope (strong area): exact, shadowing and shadowed drops in both directions are each checked once. The full suite and both coverage-gate commands still pass, and testing stops there.

### Task 6: Resolve conflicts between lower files

- **Files:** src/compose_build/conflicts.py, src/compose_build/__main__.py, tests/test_layers.py
- **Action:** Implement D-03. Lower entries are taken in precedence order: an earlier file before a later one, and within one file the earlier line first. Each entry is checked only against entries already kept, owner entries included. It is dropped and reported (sequence, file, line, and the kept sequence and file it lost to) when it duplicates, shadows or is shadowed by a kept entry. My choice for the areas CONTEXT leaves open:
  - Within a single lower file, the earlier line wins, just as an earlier file does.
  - An entry already dropped never causes a further drop.
  - When an entry has the same sequence and the same value as a kept lower-file entry, from another lower file or the same one, it is not a drop. The sequence is kept once and listed as a merged duplicate, naming both files.
  - When the kept entry is the owner's, a same-value entry stays a Task 5 drop, because BLD-03 drops every lower entry that duplicates an owner entry.

  The build writes and exits 0 when only lower files conflict.
- **Verify:** `.venv/bin/pytest tests/test_layers.py` passes and covers the following.
  - AC4: an owner file plus lower files L1 (`ab: 1`) and L2 (`ab: 2`, `abc: 3`) build with exit 0. The dict has `ab` = `1` and no `abc`. The report names `ab` and `abc` with L2's file name.
  - The same sequence and character (`'a: á`) in L1 and L2 appears once in the dict and is reported as a merged duplicate, not as a drop.
  - Owner `wine`, L1 `win`, L2 `winter`: `win` is dropped and `winter` is kept.
  - Within one lower file, `ab` then `a` keeps `ab` and drops `a`.

  Testing scope (strong area): these four checks pin precedence across files, precedence within a file, merging and the no-cascade rule. The full suite and both coverage-gate commands still pass, and testing stops there.

### Task 7: Report malformed input with file and line

- **Files:** src/compose_build/reader.py, src/compose_build/__main__.py, tests/test_malformed.py
- **Action:** Implement D-08. Each of the following is a problem reported on standard error with the file name and 1-based line, and none is silently dropped or written as `None`:
  - an empty value (a plain empty scalar, which is YAML's null, or a quoted `""`)
  - a scalar key or value carrying an explicit tag other than the string tag (`!!int 5`, `!!binary ...`, `!custom x`)
  - a value or key that is a mapping or sequence (a merge key `<<: *anchor` lands here)
  - a document whose root is not a mapping, an empty document, or more than one document (read with `yaml.compose_all`)
  - a file that does not parse as YAML, reported with the parser's mark line

  Any of these problems in any file refuses the build, with exit 1 and nothing at the output path, the same as Task 4's refusal. My choice: a malformed lower entry has no valid value to keep or drop, and a generated layer carrying one is broken. Following D-01, a typed `~`, `null`, `No`, `on` or `yes` value is text and inserts those characters. Only an empty value is the null D-08 means.
- **Verify:** `.venv/bin/pytest tests/test_malformed.py` passes and covers the following.
  - An owner file with `a:` exits 1, names the file and line 1, and leaves no file at `-o`.
  - `b: ""` is reported.
  - `c: !!int 5` is reported.
  - `d: [x]` is reported.
  - A file holding a top-level list is reported.
  - A file with a YAML syntax error is reported with its file name and does not raise a traceback.
  - A malformed entry in a lower file refuses the build.
  - `t: ~` builds, and the dict inserts `~`.

  Testing scope: one check per malformed shape that D-08 names, plus the typed-`~` boundary. The full suite and both coverage-gate commands still pass, and testing stops there.

### Task 8: Keep every key and value exact in the written dict

- **Files:** src/compose_build/emit.py, tests/test_emit.py
- **Action:** Implement D-06's escaping and order. In every quoted key and value, write `\` as `\\` and `"` as `\"`. Escape keys as well as values, because Phase 5's `"` diaeresis lead makes `"` a key character. Leave `}`, `;`, `=`, `:` and spaces as written. Never post-process the emitted text with regex substitutions, because gen-compose's `re.sub('},*', '};')` and `re.sub('": ', '" = ')` passes are what corrupt such values (D-04). Write non-ASCII, non-BMP emoji included, as raw UTF-8. Write `^` and `~` as plain quoted keys. Emit children in first-appearance order. Correctness is judged on the parsed structure, not on byte equality with gen-compose or the live dict.
- **Verify:** `.venv/bin/pytest tests/test_emit.py` passes and covers the following.
  - AC5: a file whose values are `a}b`, `x": y`, `say "hi"` and `back\slash`, plus a key containing `"` and a key containing `\`, builds. `plutil -lint` reports the dict OK, and `plutil -convert json -o -` returns each value and key character exactly as written.
  - The emoji 🤫 round-trips.
  - `^2` and `~n` appear as `§`→`^`→`2` and `§`→`~`→`n`.
  - In the emitted text, a sequence `b` written before `a` appears before it.

  Then from the repo root, `.venv/bin/pytest --cov=src --cov-branch --cov-report=json` passes and `node .github/cadence/coverage-report-check.mjs --format python --report coverage.json` exits 0 with lines and branches at or above 85 (AC6). Testing scope: the four characters D-04 names, one emoji and the two modifier-symbol keys. Order is checked once, and testing stops when the gate passes.

## Notes

- Recalled prior art, cited from `.planning/phases/1/CONTEXT.md` (phase 1): D-01 shapes Task 2's reader and Task 7's typed-`~` boundary, D-02 the argument order in Tasks 2 and 5, D-03 Task 6, and D-04 the bans on gencompose imports and regex post-passes in Tasks 2 and 8.
- Choices made under the owner's 26 Oct decision:
  - The one command is `python -m compose_build`, with no `[project.scripts]` entry.
  - The default output path resolves from the package's location to the repo's `build/`, not from the working directory.
  - Malformed input in any file refuses the build.
  - Within one lower file, the earlier line wins.
  - A dropped entry causes no further drops.
  - A typed `~` or `null` value is text.
- No warning is planned for `@`, `$` or `#` in sequences (CONTEXT flagged assumption). No locked decision asks for one, and no current key uses them.
- An empty key is not a D-08 case, so no task adds a separate check for it. In the owner's file, an empty sequence is a prefix of every other sequence, so Task 4 already reports it as a shadow.
- `-o` into `~/Library/KeyBindings/` is refused as a usage error (Task 2), so Task 4's removal of a stale output can never delete the live dict.
- Task 4's exact sets were computed on 2026-12-06 by a node-level probe of `git show 27ab56b:mappings.yaml`: duplicates `{chi}`, exactly the ten listed prefix pairs, and no empty or non-string value. Task 7 therefore adds no problems to that fixture.
- A refusal removes any file already at the output path, including a dict an earlier successful build left in `build/`, as AC3 requires. The live-file risk this carries is closed by Task 2's guard on `~/Library/KeyBindings/`. Revised after the plan review (`records/REVIEW-plan.md`, both findings).
- The `test` workflow is committed, but `git.forge_provider` is unset, so it cannot run and `test-policy check` reports enforcement as unavailable. The gate is proven locally by the two accepted commands until a forge is configured.
