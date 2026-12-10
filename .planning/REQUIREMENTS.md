# Requirements: Compose

**Defined:** 2026-12-06
**Core Value:** Every sequence in the owner's files is typable: nothing is silently hidden behind a shorter sequence or lost to a key collision.

## Active

No cycle open. v1.0 shipped all 19 of its requirements; their ids are in `## Shipped` below, and the full text is in git history and `.planning/_archive-v1.0/`. `/cad-phase add` opens the next cycle. The deferred ids under `## v2 Requirements` stay there until a cycle picks them up.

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
*Last updated: 2026-12-10 after /cad-milestone v1.0 (close only)*
