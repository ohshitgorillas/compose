# Compose

## What This Is

A macOS Compose key for the owner: press `§`, then type a short sequence, and a symbol, accented letter or emoji appears (`§tm` → ™, `§lol` → 😂). Sequences live in YAML files that build into `~/Library/KeyBindings/DefaultKeyBinding.dict`. The `§` key comes from `KC_NUBS` on the owner's QMK keyboards (`~/qmk_userspace`). v1.0 added accented letters for Spanish, German, French and pinyin, and a build that never silently loses a sequence.

## Core Value

Every sequence in the owner's files is typable: nothing is silently hidden behind a shorter sequence or lost to a key collision.

## Requirements

### Validated

- ✓ Compose `§` sequences insert text in Cocoa apps through `DefaultKeyBinding.dict` - existing
- ✓ Keyboard symbols (↑ ⌘ ⌥ ⇧ ⌫ …), typographic punctuation (– — « » … ‽), vulgar fractions, currency (¢ £ € ¥), math (² ≤ ≥ ° ∞ ÷ √ ±), Greek letters, ©/®/™, Old English letters (Æ Œ Ƿ) and ñ/Ñ - existing
- ✓ `§` is sent by `KC_NUBS` from the QMK keymaps (double-tap Fn on frogec, an Fn-layer key on the 60% and Planck layouts) - existing
- ✓ A build that reads keys exactly as typed, finds duplicates and shadowed names across layered files, lets the owner's names win, and refuses to build when the owner's own file conflicts - v1.0
- ✓ The owner's own mappings fixed and trimmed: no dead or blank sequences, and the 13 emoji that clash with another sequence moved to `attic.yaml` - v1.0
- ✓ A one-command install that backs up the live dict first, and a restore - v1.0
- ✓ Greek as `*` then a letter, keeping names only for the hard-to-remember letters - v1.0
- ✓ Accented letters for Spanish, German and French, generated from Unicode data - v1.0
- ✓ Pinyin tone letters, with `v` as the caron lead and `v` standing for ü - v1.0
- ✓ å Å ø Ø (`oa` `oA` `/o` `/O`) and every letter that takes a tilde, ã ẽ ĩ õ ũ ṽ ỹ and capitals (`~` then the letter), added on the owner's request after the v1.0 close - task
- ✓ Central and Eastern European letters: acute, circumflex, cedilla and caron (`v`) leads on consonants and y, plus ł đ ð þ as `/l` `/d` `dh` `th`, added on the owner's request after the v1.0 close - task
- ✓ Money puts the symbol first, `|c` ¢ `-L` £ `=E` € `=Y` ¥, replacing `c|` `L-` `E=` `Y=`, on the owner's request after the v1.0 close - task
- ✓ The letter-first `n~` and `N~` removed, so ñ and Ñ are only `~n` and `~N`, on the owner's request after the v1.0 close - task
- ✓ `del` gives ⌦, replacing `delete`, on the owner's request after the v1.0 close - task
- ✓ Halves and quarters, `12` ½ `14` ¼ `34` ¾, on the owner's request after the v1.0 close - task
- ✓ Helium isotopes `3h` ³He `4h` ⁴He, and `=-` `-=` ≡ (identical to, defined as), on the owner's request after the v1.0 close - task
- ✓ More math, `int` ∫ `part` ∂ `prop` ∝ `inc` ∆ `elem` ∈ `perp` ⊥, on the owner's request after the v1.0 close - task
- ✓ More isotopes, `2h` ²H `8u` ²³⁸U `5u` ²³⁵U `40a` ⁴⁰Ar and `4p`-`8p` ²⁰⁴Pb-²⁰⁸Pb, on the owner's request after the v1.0 close - task
- ✓ Thorium isotopes, `0t` ²³⁰Th `2t` ²³²Th, on the owner's request after the v1.0 close - task
- ✓ IPA as `[` then the keystrokes of SIL's IPA keyboard, `[e=` ə `[s=` ʃ `[n>` ŋ, 154 sequences in the generated `ipa.yaml`; a superscript is `^` first (`[^h` ʰ) and a sequence another one starts with ends in `.` (`[}.` ˈ), on the owner's request after the v1.0 close - task
- ✓ Two printed cheat sheets in `docs/`, both tracked: `cheatsheet.html`, one page for everything but IPA, and `ipa.html`, five pages that teach IPA again from the IPA chart and the Handbook and print every `ipa.yaml` sequence whole from `§`; a test holds the IPA sheet to the mapping, on the owner's request after the v1.0 close - task
- ✓ 🙏 is `ty`, replacing `wai`, and ten emoji are back from the attic: `mushroom` 🍄 `chili` 🌶 `sunflower` 🌻 `rainbow` 🌈 `wine` 🍷 `beer` 🍺 under their old names, 🐝 as `bee` then space, and 🤫 🐙 🍊 renamed `shh` `kraken` `oj` (`ssh` `octo` `orange` clash with ß © ®); `sun` `rain` `win` stay in `attic.yaml`, on the owner's request after the v1.0 close - task
- ✓ A third printed cheat sheet, `docs/emoji.html`, one page for the emoji, generated from the emoji section of `mappings.yaml` by `python -m compose_build.emoji`, with a trailing space printed as `␣`; a test holds the tracked sheet to the mapping, on the owner's request after the v1.0 close - task

### Active

No cycle open.

**v1.0, closed 2026-12-10 (close only, no next cycle opened).**
- Requirements: BLD-01–04, MAP-01–04, INST-01–02, GRK-01–03, ACC-01–04, PIN-01–02 (19). Delivered over 6 phases and 63 commits on `cadence/v1.0` before the close, 2026-12-06 to 2026-12-10.
- Audit: PASS. All 19 requirements trace through phase, plan and verification, and 40 of 40 acceptance criteria are covered by UAT. Owner-typed TextEdit checks were optional by the owner's decision.
- Version: no version bump. This is a non-release milestone with no tag, and no plugin manifest. `pyproject.toml` is unchanged at 0.1.0.
- Records:
  - Shipped rows are in REQUIREMENTS.md `## Shipped`.
  - Phase narrative (CONTEXT, PLAN, SUMMARY, UAT, reviews) is in `.planning/_archive-v1.0/`.
  - Recall residue is in `.planning/records/ARCHIVE.md` under `## v1.0`.
- Outstanding: merging `cadence/v1.0` into `master` is `/cad-land`'s job. The remote `origin` is the public GitHub repository `ohshitgorillas/compose`, which the owner made on 2026-12-10.
- Deferred to v2: DISC-01 (cheat sheet) and REACH-01 (Compose outside Cocoa apps).

### Out of Scope

- Importing a whole XCompose table - thousands of unused entries that would collide with the owner's names; the owner wants only what they use
- Languages beyond Spanish, German, French and pinyin - not typed by the owner, except the letters the owner asked for after v1.0 (å ø, the tilde letters, Central and Eastern European letters)
- Compose in apps outside the Cocoa text system (JetBrains editors, Qt apps) - a `DefaultKeyBinding.dict` limit; would need a different mechanism (QMK- or Karabiner-side), deferred to v2

## Context

- **Layout:**
  - The owner's file is `mappings.yaml`. It is the top layer.
  - The generated lower layers are `accents.yaml`, `pinyin.yaml` and `ipa.yaml`.
  - `attic.yaml` holds the moved emoji that have not been restored. The build does not load it.
  - The `compose_build` package lives in `src/compose_build/`: `python -m compose_build mappings.yaml accents.yaml pinyin.yaml ipa.yaml` builds the dict, and `.install` and `.restore` put it live or take it back.
  - Tests live in `tests/`. They include an AppKit key-event probe that types sequences against a scratch dict.
  - `compose/` is the old gen-compose venv. The build no longer uses it.
- **No timeout:** `DefaultKeyBinding.dict` fires as soon as a sequence matches, so a sequence is unreachable if a shorter one is its prefix. The build reports or refuses every such shadow rather than resolving it silently.
- **Modifier characters in keys:** `DefaultKeyBinding.dict` reads `^ ~ $ @ #` in a key as modifier flags. The emitter backslash-escapes them, and `\` too, so `§^2` and `§~n` fire. This is undocumented by Apple and was proven by experiment on Darwin 27.0.0. The key-event probe pins it.
- **Karabiner:** on Apple keyboards (vendor 1452) `non_us_backslash` is remapped to the grave key, so `§` comes only from the QMK boards.
- **Testing:** focused scope, pytest with 85% line and branch coverage over `src/**`. `.github/workflows/test.yml` runs the suite and the coverage gate on macOS for every push to `origin` on GitHub.

## Constraints

- **Mechanism:** output is `DefaultKeyBinding.dict` - no timeouts and no modifiers in sequences, and apps must be restarted to pick up changes
- **Owner's names win:** an added layer never takes a sequence the owner's own file defines or needs
- **Prefix-free:** the merged set of sequences must have no sequence that is a prefix of another

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Compose via `DefaultKeyBinding.dict` generated by gen-compose | macOS has no Compose key; the key-binding file is the built-in hook | ✓ good (generator replaced by `compose_build` in v1.0) |
| `§` (`KC_NUBS`) as the Compose key | An unused key the QMK boards can send without a modifier | ✓ good |
| Layered files with the owner's layer on top | Added sets must never override or shadow the owner's names (owner's decision, 2026-12-06) | ✓ good - shipped v1.0 |
| Accents use a mark lead then the letter (`'e` é, `` `e `` è, `"u` ü, `,c` ç, `^o` ô, `~n` ñ, `_a` ā) | None of the owner's names start with `'` `` ` `` `,` `"`, so accents cannot collide with words | ✓ good - shipped v1.0 (`^` and `~` need the key escape above) |
| `v` is the caron lead, and `v` stands for ü in pinyin (`§va` ǎ, `§vv` ǚ) | A caron looks like a small v; pinyin typists already write ü as v (owner's decision, 2026-12-06) | ✓ good - shipped v1.0 |
| Greek is `*` then a letter (RFC 1345 letters); only `eta`, `xi`, `psi`, `omega` and their capitals keep names (`theta` and `Theta` were dropped after v1.0 so `th` and `TH` give þ and Þ; θ is `*h`); `Sigma` becomes `sum` (∑) | Spelled-out names caused most collisions (mu/mushroom, up/upsilon, chi/chili); names stay where the letter is hard to recall (owner's decision, 2026-12-06) | ✓ good - shipped v1.0 |
| The 13 emoji that clash with another sequence move to an unloaded attic file; the other 76 stay | Owner's decision (2026-12-07), replacing the earlier cut to `lol`, `rofl` and `sob`; the attic keeps the moved ones restorable | ✓ good - shipped v1.0; ten restored on the owner's decision (2026-12-15), three of them renamed, leaving `sun` `rain` `win` in the attic |

---
*Last updated: 2026-12-10 after /cad-milestone v1.0 (close only)*
