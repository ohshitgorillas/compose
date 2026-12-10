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

## Shipped

Delivered and verified. Kept as rows for shipped-scope trace; git history
holds the full requirement text. Archived out of `## Traceability` so a new
milestone's audit starts clean (the audit seam parses only the Traceability
table).

| Requirement | Phase | Status | Milestone |
|-------------|-------|--------|-----------|
| BLD-01 | 1 | Complete | v1.0 |
| BLD-02 | 1 | Complete | v1.0 |
| BLD-03 | 1 | Complete | v1.0 |
| BLD-04 | 1 | Complete | v1.0 |
| MAP-01 | 2 | Complete | v1.0 |
| MAP-02 | 2 | Complete | v1.0 |
| MAP-03 | 2 | Complete | v1.0 |
| MAP-04 | 2 | Complete | v1.0 |
| INST-01 | 3 | Complete | v1.0 |
| INST-02 | 3 | Complete | v1.0 |
| GRK-01 | 4 | Complete | v1.0 |
| GRK-02 | 4 | Complete | v1.0 |
| GRK-03 | 4 | Complete | v1.0 |
| ACC-01 | 5 | Complete | v1.0 |
| ACC-02 | 5 | Complete | v1.0 |
| ACC-03 | 5 | Complete | v1.0 |
| ACC-04 | 5 | Complete | v1.0 |
| PIN-01 | 6 | Complete | v1.0 |
| PIN-02 | 6 | Complete | v1.0 |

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

---
*Last updated: 2026-12-06 after /cad-adopt*
