# Phase 2: Clean the owner's mappings - Context

Gathered: 2026-12-07
Feeds: /cad-plan 2

## Scope boundary

In: Edit `mappings.yaml` so that `python -m compose_build mappings.yaml` builds with no problems. Give the six blank values real characters, remove the second `chi` and `upsilon`, and move the 13 emoji entries that clash with another sequence to `attic.yaml`. Add a build check that refuses private-use characters in values. Add tests that pin the cleaned file.
Out: Writing to `~/Library/KeyBindings/`, and install or restore (Phase 3). Greek by lead, retiring the other spelled-out names, and `Sigma` → `sum` (Phase 4). Accent and pinyin layers (Phases 5-6). Any change to the 76 emoji that stay.
Deferred: An emoji system, shortcodes such as `§:eyes:` → 👀 generated from Unicode emoji names, becomes a new phase after Phase 3 with its own requirement. The owner wants to reach any emoji without an app's menu, and agreed to a new phase (2026-12-07). Add it with /cad-phase. That phase decides what happens to the owner's faces that start with `:` (`:f`, `:r`, `:z`, `:oo` would hide every shortcode starting with those letters).
Plan shape: one plan (4 requirements, 7 criteria; settled without an ask, as a planning-internal choice under the owner's 26 Oct decision). The analyzer pass was skipped for the same reason: the phase's only surface, `mappings.yaml`, was read in full and built in this session.

## Durable decisions

- D-01 (Attic): `attic.yaml` sits at the repo root in the same YAML format as `mappings.yaml`. It holds removed entries with their keys and values unchanged, so the owner can copy any line back. The build command is `python -m compose_build mappings.yaml`, and no build or install command ever names `attic.yaml`. Evidence: `.planning/REQUIREMENTS.md` MAP-04, `src/compose_build/__main__.py` (it builds only the files given on the command line).
- D-02 (Private-use refusal): A value that contains a private-use code point (U+E000–U+F8FF, U+F0000–U+FFFFD or U+100000–U+10FFFD) is malformed input. It is reported with file and line, and it refuses the build, as other malformed input does (Phase 1 D-08). Today's build does not see these characters: it reports 13 problems in `mappings.yaml` and none of them is on lines 66, 71-74 or 123. Without the check, a generated layer could bring blank characters back silently. Evidence: `mappings.yaml` lines 66, 71-74, 123 (U+E09F, U+E0A2, U+E09C, U+E06A), build run 2026-12-07, `src/compose_build/__main__.py` (malformed input in any file refuses).

## Decisions

- D-03 (Blank values): `times` → × (U+00D7), `~=` and `=~` → ≈ (U+2248), `/=` and `=/` → ≠ (U+2260), `SS` → ẞ (U+1E9E). The targets come from the file's own comments and from PROJECT.md. Evidence: `mappings.yaml` lines 66, 71-74, 123; `.planning/PROJECT.md` Context.
- D-04 (Clashing emoji): The 13 emoji entries in a shadow pair move to `attic.yaml`: `bee`, `beer`, `rain`, `rainbow`, `sun`, `sunflower`, `win`, `wine` (pairs that are both emoji), and `ssh`, `octo`, `orange`, `mushroom`, `chili` (hidden by `ss`, `oc`, `or`, `mu`, `chi`). The other 76 emoji entries stay as they are. The commented `#joy` and `#sob` lines at the top are removed. This is the owner's decision (2026-12-07), which replaces the earlier cut to `lol`, `rofl` and `sob`. Evidence: build run on `mappings.yaml` (2026-12-07), dry run with these entries removed (exit 0), `.planning/REQUIREMENTS.md` MAP-04 (row updated to match).
- D-05 (Greek): The second `chi` (line 111) is removed. `upsilon` is removed now: `up` (↑) already hides it, so nothing typable is lost, and υ returns as `*u` in Phase 4. `mu`, `chi`, `Sigma` (∑) and the other names stay until Phase 4. Evidence: `mappings.yaml` lines 6, 93, 102, 111; `.planning/ROADMAP.md` Phase 4.
- D-06 (No, 00, 03): No file change is needed. Phase 1's build already reads these keys as typed. Tests pin them. Evidence: `src/compose_build/reader.py`, Phase 1 AC1.

## Acceptance criteria

- [ ] AC1: `python -m compose_build mappings.yaml` exits 0, prints nothing to stderr, and writes `build/DefaultKeyBinding.dict`.
- [ ] AC2: No value in `mappings.yaml` or `attic.yaml` contains a code point in U+E000–U+F8FF, and in the built dict (read with `plutil -convert json`) `times` inserts × (U+00D7), `~=` and `=~` insert ≈ (U+2248), `/=` and `=/` insert ≠ (U+2260), and `SS` inserts ẞ (U+1E9E).
- [ ] AC3: Building a file whose value contains U+E000 exits non-zero, leaves no file at the output path, and the report names the file and line.
- [ ] AC4: The built dict maps `No` to №, `00` to ‰ and `03` to ↉.
- [ ] AC5: The built dict contains none of `bee`, `beer`, `rain`, `rainbow`, `sun`, `sunflower`, `win`, `wine`, `ssh`, `octo`, `orange`, `mushroom` and `chili`. Each of them is in `attic.yaml` with its key and value from baseline 27ab56b, and `ss`, `oc`, `or`, `mu` and `chi` insert ß, ©, ®, μ and χ.
- [ ] AC6: Every other entry of `mappings.yaml` at baseline 27ab56b, the other 76 emoji included, is in the built dict with its baseline value. The exceptions are `upsilon` (removed) and the six values AC2 fixes.
- [ ] AC7: The test suite passes with at least 85% line and 85% branch coverage over `src/`.

## Flagged assumptions

- `.planning/ROADMAP.md` Phase 2 still reads "only the emoji the owner uses", and its SC4 still says `lol`, `rofl` and `sob` and no other emoji. `.planning/PROJECT.md` Key Decisions still says the emoji were cut to those three. This file and MAP-04 now supersede them. Likely; if wrong: /cad-verify checks the stale SC4 and fails a phase that met AC5 and AC6. Fix with /cad-phase edit 2.
- `attic.yaml` keeps its own internal clashes (`bee`/`beer`, `rain`/`rainbow`, `sun`/`sunflower`, `win`/`wine`). It is never built, so they do no harm, and copying both of a pair back is refused by the build. Confident; if wrong: none, since the build reports it.
- Whether the six repaired values are written as literal characters or as YAML escapes is the planner's call. Confident; if wrong: none, since AC2 checks the built dict.
