# Requirements: Compose

**Defined:** 2026-12-06
**Core Value:** Every sequence in the owner's files is typable: nothing is silently hidden behind a shorter sequence or lost to a key collision.

## Active

Committed scope. Each maps to exactly one roadmap phase.

### Build

- [ ] **BLD-01**: User can build the key-binding dict from an ordered list of mapping files with one command, and every key is read exactly as typed (`No`, `00`, `13`, `on`, `yes` stay text).
- [ ] **BLD-02**: User sees every duplicate sequence and every sequence hidden behind a shorter one, within and across files, before anything is written.
- [ ] **BLD-03**: User's own file always wins: an entry from a lower file that duplicates, shadows or is shadowed by one of the owner's is dropped, and every drop is listed by sequence and file.
- [ ] **BLD-04**: User gets no output, and a list of each problem, when their own file has a duplicate or a shadowed sequence.

### Mappings

- [ ] **MAP-01**: User can type × ≈ ≠ ẞ with `times`, `~=`/`=~`, `/=`/`=/` and `SS`, with no blank characters anywhere in the mappings.
- [ ] **MAP-02**: User can type № with `No`, ‰ with `00` and ↉ with `03`.
- [ ] **MAP-03**: User's own file has no duplicate or shadowed sequence.
- [ ] **MAP-04**: User keeps every emoji except the 13 that clash with another sequence, which move to an attic file the build does not load and the user can copy entries back from.

### Install

- [ ] **INST-01**: User can install the built dict to `~/Library/KeyBindings/DefaultKeyBinding.dict` with one command, which first saves the current live dict under a timestamped name.
- [ ] **INST-02**: User can put the previous dict back with one command.

### Greek

- [ ] **GRK-01**: User can type every Greek letter, lower case and capital, as `*` then a letter (RFC 1345 letters: `*a` α … `*y` η, `*h` θ, `*c` ξ, `*q` ψ, `*w` ω; `*W` Ω).
- [ ] **GRK-02**: User can still type η θ ξ ψ ω and Θ Ξ Ψ Ω by name (`eta`, `theta`, `Theta`, `xi`, `Xi`, `psi`, `Psi`, `omega`, `Omega`); the other spelled-out Greek names are gone.
- [ ] **GRK-03**: User can type ∑ with `sum`, separate from Greek Σ (`*S`).

### Accents

- [ ] **ACC-01**: User can type Spanish á é í ó ú ñ ü ¿ ¡ and the capital letters.
- [ ] **ACC-02**: User can type German ä ö ü and Ä Ö Ü, with ß and ẞ still typable.
- [ ] **ACC-03**: User can type French é è ê ë à â î ï ô û ù ü ÿ ç and their capitals, with æ and œ still typable.
- [ ] **ACC-04**: Every accent sequence is a mark lead then the letter (`'` acute, `` ` `` grave, `"` diaeresis, `,` cedilla, `^` circumflex, `~` tilde), and each lead fires in a restarted Cocoa app, `^` and `~` included.

### Pinyin

- [ ] **PIN-01**: User can type ā á ǎ à and the same four tones on e, i, o and u, plus capitals, with `_` (macron), `'` (acute), `v` (caron) and `` ` `` (grave) as leads.
- [ ] **PIN-02**: User can type ǖ ǘ ǚ ǜ (and capitals) with `v` standing for ü: `_v`, `'v`, `vv`, `` `v ``.

## v2 Requirements

Deferred. Tracked, not in the current roadmap.

### Discoverability

- **DISC-01**: User can see every available sequence in a cheat sheet generated from the same files.

### Reach

- **REACH-01**: User can use Compose in apps outside the Cocoa text system (JetBrains, Qt).

## Out of Scope

| Feature | Reason |
|---------|--------|
| Importing a full XCompose table | Thousands of unused entries that collide with the owner's names |
| Languages beyond Spanish, German, French and pinyin | Not typed by the owner |
| Timed sequences (fire `bee` if nothing follows) | `DefaultKeyBinding.dict` has no timeout |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| BLD-01 | Phase 1 | Complete |
| BLD-02 | Phase 1 | Complete |
| BLD-03 | Phase 1 | Complete |
| BLD-04 | Phase 1 | Complete |
| MAP-01 | Phase 2 | Complete |
| MAP-02 | Phase 2 | Complete |
| MAP-03 | Phase 2 | Complete |
| MAP-04 | Phase 2 | Complete |
| INST-01 | Phase 3 | Complete |
| INST-02 | Phase 3 | Complete |
| GRK-01 | Phase 4 | Complete |
| GRK-02 | Phase 4 | Complete |
| GRK-03 | Phase 4 | Complete |
| ACC-01 | Phase 5 | Complete |
| ACC-02 | Phase 5 | Complete |
| ACC-03 | Phase 5 | Complete |
| ACC-04 | Phase 5 | Complete |
| PIN-01 | Phase 6 | Complete |
| PIN-02 | Phase 6 | Complete |

---
*Last updated: 2026-12-06 after /cad-adopt*
