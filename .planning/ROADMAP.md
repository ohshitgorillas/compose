# Roadmap: Compose

## Overview

The build comes first, because every later change is checked by it: nothing can be added safely until duplicates and shadowed sequences are caught before writing. The owner's own file is cleaned next so that the build passes on real data, then a safe install puts it live and confirms early whether the `^` and `~` leads fire. With a clean, installed base, each new family lands as its own slice the owner can type straight away: Greek, then the European accents, then pinyin, which reuses the acute and grave leads the accents establish.

## Phases

- [x] **Phase 1: Conflict-checked build** - One command builds the dict from layered files and reports or refuses every conflict
- [x] **Phase 2: Clean the owner's mappings** - Fix blank and dead sequences, move the 13 clashing emoji to an attic file
- [ ] **Phase 3: Safe install** - Install with a timestamped backup, and restore, one command each
- [ ] **Phase 4: Greek by lead** - Greek as * then a letter, names kept for the hard ones
- [ ] **Phase 5: European accents** - Spanish, German and French letters as a mark lead then the letter
- [ ] **Phase 6: Pinyin tones** - Pinyin tone letters with v as the caron lead and v for ü

## Phase Details

### Phase 1: Conflict-checked build
**Goal:** One command builds the key-binding dict from ordered mapping files, reads keys as typed, and reports or refuses every conflict instead of losing it.
**Depends on:** Nothing (first phase)
**Requirements:** BLD-01, BLD-02, BLD-03, BLD-04
**Success Criteria:**
1. Building a file with `No: №`, `00: ‰` and `13: ⅓` produces three separate sequences, `No`, `00` and `13`, each inserting its own character.
2. Building an owner file with `win` above a lower file with `wine` and `win` outputs the owner's `win`, omits both lower entries, and the report names each dropped sequence and its file.
3. Building today's `mappings.yaml` exits non-zero, writes no dict, and lists the duplicate `chi` and all ten shadowed pairs.
4. The test suite passes with at least 85% line and 85% branch coverage over `src/`.

### Phase 2: Clean the owner's mappings
**Goal:** The owner's own file builds cleanly, with no blank characters or dead sequences, and keeps every emoji except the ones that clash with another sequence.
**Depends on:** Phase 1
**Requirements:** MAP-01, MAP-02, MAP-03, MAP-04
**Success Criteria:**
1. Building `mappings.yaml` succeeds with no problems reported.
2. No value in any loaded file contains a code point in U+E000–U+F8FF, and the built dict maps `times` to ×, `~=` and `=~` to ≈, `/=` and `=/` to ≠, and `SS` to ẞ.
3. The built dict maps `No` to №, `00` to ‰ and `03` to ↉.
4. The built dict contains none of the 13 clashing emoji (`bee`, `beer`, `rain`, `rainbow`, `sun`, `sunflower`, `win`, `wine`, `ssh`, `octo`, `orange`, `mushroom`, `chili`), each of which is in an attic file the build does not load, and every other emoji in the owner's file is in the built dict with its original value.

### Phase 3: Safe install
**Goal:** The owner can put a build live, and take it back, with one command each.
**Depends on:** Phase 2
**Requirements:** INST-01, INST-02
**Success Criteria:**
1. After install, a timestamped backup exists that is byte-identical to the dict that was live before.
2. After restore, the live dict is byte-identical to that backup.
3. After install and an app restart, the owner types `§tm`, `§^2` and `§~n` in TextEdit and gets ™, ² and ñ (a failure on `^` or `~` is recorded as the input to Phase 5's lead choice).

### Phase 4: Greek by lead
**Goal:** Any Greek letter is two keys, `*` then a letter, with names kept only for the letters that are hard to recall.
**Depends on:** Phase 3
**Requirements:** GRK-01, GRK-02, GRK-03
**Success Criteria:**
1. The built dict maps `*` plus each of the 24 RFC 1345 letters, lower case and capital, to the matching Greek letter (`*y` η, `*h` θ, `*c` ξ, `*q` ψ, `*w` ω, `*W` Ω).
2. `eta`, `theta`, `Theta`, `xi`, `Xi`, `psi`, `Psi`, `omega` and `Omega` still insert their letters, and `alpha`, `mu`, `chi`, `upsilon` and the other spelled-out names are absent from the built dict.
3. `sum` inserts ∑ (U+2211) and `*S` inserts Σ (U+03A3).
4. After install, the owner types `§*l`, `§*W` and `§psi` in TextEdit and gets λ, Ω and ψ.

### Phase 5: European accents
**Goal:** Spanish, German and French letters are a mark lead then the letter, generated from Unicode data.
**Depends on:** Phase 4
**Requirements:** ACC-01, ACC-02, ACC-03, ACC-04
**Success Criteria:**
1. The built dict contains every letter listed in ACC-01 to ACC-03, lower case and capital, each under its mark lead and base letter (`'e` é, `` `a `` à, `"u` ü, `,c` ç, `^o` ô, `~n` ñ), plus `??` ¿ and `!!` ¡.
2. The build reports no accent entry dropped against the owner's file.
3. After install, the owner types `§'e`, `§"U`, `§,c`, `§^o` and `§~n` in a restarted TextEdit and gets é, Ü, ç, ô and ñ.

### Phase 6: Pinyin tones
**Goal:** Every pinyin tone letter, ü included, is two keys, with `v` as the caron lead and `v` standing for ü.
**Depends on:** Phase 5
**Requirements:** PIN-01, PIN-02
**Success Criteria:**
1. The built dict maps `_`, `'`, `v` and `` ` `` plus each of a, e, i, o, u and their capitals to the macron, acute, caron and grave letters (`va` ǎ, `vE` Ě).
2. `_v`, `'v`, `vv` and `` `v `` insert ǖ ǘ ǚ ǜ, and `_V`, `'V`, `vV` and `` `V `` insert Ǖ Ǘ Ǚ Ǜ.
3. After install, the owner types `nǐ hǎo` and `lǚ` in TextEdit using Compose for the tone letters.
