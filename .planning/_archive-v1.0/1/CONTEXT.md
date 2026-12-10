# Phase 1: Conflict-checked build - Context

Gathered: 2026-12-06
Feeds: /cad-plan 1

## Scope boundary

In: One command that builds the key-binding dict from an ordered list of mapping files, reads every key and value as typed, finds every duplicate and prefix-shadowed sequence within and across files, drops lower-layer entries that conflict with the owner's file (reporting each), and refuses to write anything when the owner's own file conflicts. Its tests, the project environment they run in, and the coverage gate.
Out: Writing to `~/Library/KeyBindings/` and any backup or restore (Phase 3). Editing `mappings.yaml` to fix its duplicate, shadows, private-use characters or emoji (Phase 2; the Phase 1 build must refuse today's file). Greek, accent and pinyin layers (Phases 4-6). Confirming whether `^` and `~` fire as literal keys (Phase 3's live test).
Deferred: None
Plan shape: one plan (4 requirements, 6 criteria; settled without an ask, as a planning-internal choice under the owner's 26 Oct decision)

## Durable decisions

- D-01 (Key reading): Every key and value is read as text exactly as typed. YAML is read at node level with implicit type resolution off, so a repeated key is seen rather than collapsed. A plain YAML load (even `BaseLoader`) silently drops the second `chi`, and the YAML 1.1 loader turns `No` into false and `00` into 0, which then merge. Evidence: `mappings.yaml` (lines 68, 93, 111, 124), `compose/lib/python3.13/site-packages/gencompose.py` (`yaml.load(..., Loader=yaml.Loader)`), analyzer measurement 2026-12-06 (200 key nodes, 199 from BaseLoader, 198 from the 1.1 loader).
- D-02 (Layer order): In the ordered file list, the owner's file comes first, and every later file is a lower layer. This is the reverse of gen-compose, where a later file wins. Evidence: `.planning/PROJECT.md` Key Decisions (layered files, owner's layer on top, the owner's decision of 2026-12-06), `.planning/ROADMAP.md` Phase 1 SC2, `gencompose.py` (`all_maps.update`).
- D-03 (Conflicts between lower layers): When two lower layers conflict and the owner's file is not involved, the higher layer's entry wins, every dropped entry is reported by sequence and file, and the build still writes. The same sequence with the same character in two lower layers (for example `'a` → á in both accents and pinyin) is kept once and listed in the report as a merged duplicate. Evidence: `.planning/REQUIREMENTS.md` (BLD-02 requires the conflict to be shown; BLD-03 and BLD-04 cover only conflicts involving the owner's file), `.planning/ROADMAP.md` (Phases 5 and 6 share the `'` and `` ` `` leads).
- D-04 (gen-compose replaced): The new build does its own reading, conflict checks and writing. It does not call gen-compose's merge or emit code. gen-compose coerces keys (`on`/`yes` → True, `~` → None, `No`/`00` → 0), lets the shorter sequence of a prefix pair win silently, lets a later file win an exact duplicate silently, writes a null value as `None`, drops an empty value, and corrupts values containing `}` or `": ` through regex post-passes. gen-compose is a reference for the tree layout and leaf format only. Evidence: `gencompose.py` (`key_nest`, `merge`, `read_paths`, `re.sub('},*', '};')`, `re.sub('": ', '" = ')`), reproduced by the analyzer on 2026-12-06.

## Decisions

- D-05 (Refusal): A duplicate or shadowed sequence inside the owner's file makes the build exit non-zero and list every problem, and it writes no dict at the output path, neither partial nor empty. Evidence: `.planning/REQUIREMENTS.md` BLD-04, `.planning/ROADMAP.md` Phase 1 SC3.
- D-06 (Output format): The dict has the same shape as gen-compose's correct output: a `"§"` root, one character per nesting level, `("insertText:", "<value>")` leaves, JSON-style string escaping (`"` → `\"`, `\` → `\\`), raw UTF-8 for non-ASCII, and `^` and `~` as plain quoted keys, as today, until Phase 3's live test says otherwise. Sequences are emitted in file order. Correctness is checked on the parsed structure (`plutil -convert json`), not by byte comparison with gen-compose or the live dict. Evidence: `gencompose.py` (`data_to_mac_dict`), `~/Library/KeyBindings/DefaultKeyBinding.dict` (passes `plutil -lint`).
- D-07 (Output location): By default the build writes `build/DefaultKeyBinding.dict` inside the repo, which git ignores, or writes to a path given on the command line. It never writes to `~/Library/KeyBindings/` in this phase. Evidence: `.planning/ROADMAP.md` Phase 3.
- D-08 (Malformed input): An empty or null value, a non-string scalar that cannot be read as text, and a file that is not one flat mapping of scalars are each reported as a problem with file and line. None is silently dropped or written as `None`. Evidence: `gencompose.py` (`key_nest` `if not v`, `str(v)`), `.planning/PROJECT.md` Core Value.
- D-09 (Environment): A `pyproject.toml` declares the build's dependencies (PyYAML) and test extras (pytest, pytest-cov), run from a project venv of its own. The existing self-ignoring `compose/` venv holding gen-compose is left untouched. Evidence: `compose/pyvenv.cfg`, `.github/cadence/coverage-policy.json` (excludes `compose/**`), pytest absent from both the venv and Homebrew python.
- D-10 (Criterion 3 fixture): The criterion-3 test builds a fixture copied from `mappings.yaml` at commit 27ab56b, because Phase 2 rewrites the live file. Evidence: `git show 27ab56b`, `.planning/ROADMAP.md` Phase 2.

## Acceptance criteria

- [ ] AC1: Building a file with `No: №`, `00: ‰`, `13: ⅓`, `on: a` and `yes: b` produces five separate sequences, `No`, `00`, `13`, `on` and `yes`, each inserting its own character in the built dict.
- [ ] AC2: Building an owner file with `win` above a lower file with `wine` and `win` produces a dict whose `win` inserts the owner's value and which has no `wine`, and the report names both dropped sequences, `win` and `wine`, each with the lower file's name.
- [ ] AC3: Building the fixture copied from `mappings.yaml` at commit 27ab56b exits non-zero, leaves no file at the output path, and lists the duplicate `chi` and the ten shadowed pairs bee→beer, chi→chili, mu→mushroom, oc→octo, or→orange, rain→rainbow, ss→ssh, sun→sunflower, up→upsilon and win→wine.
- [ ] AC4: Building an owner file with two lower files that conflict only with each other exits zero, keeps the higher lower file's entry, and the report names the dropped sequence and its file.
- [ ] AC5: Values containing `}`, `": `, `"` and `\` appear exactly as written when the built dict is converted with `plutil -convert json`, and `plutil -lint` passes on the built dict.
- [ ] AC6: The test suite passes with at least 85% line and 85% branch coverage over `src/`.

## Flagged assumptions

- The coverage policy's second command calls `.github/cadence/coverage-report-check.mjs`, which is not in the repo (only `coverage-policy.json` is). Likely; if wrong: the coverage gate command fails on a missing script, so the plan must add it or say how the gate runs.
- `^` and `~` written as plain quoted keys fire as literal characters. Unclear (needs a live test); if wrong: `§^2` and `§~n` do nothing, and Phase 3 SC3 records it as the input to Phase 5's lead choice.
- `@`, `$` and `#` are modifier symbols in key-binding syntax too. None appear in today's keys. Unclear; if wrong: a later layer using them yields dead sequences. Whether the build should warn on them is the planner's call.
- Cocoa's key-binding loader reads raw UTF-8 non-BMP characters (emoji) correctly. Likely (today's live dict works this way); if wrong: emoji leaves need `\U` escapes.
- Which YAML approach keeps duplicate nodes with typing off (PyYAML composer with a string-only resolver, or another library) is the planner's call. Likely PyYAML suffices; if wrong: a library change inside `src/` only.
