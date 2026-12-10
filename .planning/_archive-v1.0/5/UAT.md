---
status: testing
phase: 5
fields_version: 1
started: 2026-12-09
updated: 2026-12-09
---

## Items

### 1. Layered build is clean and holds every accent
expected: `python -m compose_build mappings.yaml accents.yaml` exits 0 with empty stderr; in plutil JSON with D-01 escapes removed, all 42 letters sit under lead and base, lower and capital ('e é, `a à, "u ü, "Y Ÿ, ,c ç, ^o ô, ~n ñ), and ?? gives ¿, !! gives ¡
criterion: AC1
status: pass
first_pass: pass
source: model
evidence: `python -m compose_build mappings.yaml accents.yaml -o b.dict` -> exit 0, stderr 0 bytes; `plutil -convert json`, keys unescaped and flattened: all 42 D-04 letters equal NFC(base + U+0301/0300/0302/0308/0303/0327) under their lead and base, lower and capital ('e é, `a à, "u ü, "Y Ÿ, ,c ç, ^o ô, ~n ñ); ?? ¿, !! ¡ (HEAD f20eca7). Test: tests/test_mappings.py::test_layered_build_with_accents asserts (code, err) == (0, '') and the full dict equal to a hand-written 44-entry accent table plus the owner's 209.

### 2. Built dict holds exactly 253 sequences with carried-over values unchanged
expected: 253 sequences = 209 from mappings.yaml + 44 from accents.yaml; ss ß, SS ẞ, ae æ, AE Æ, oe œ, OE Œ unchanged from the Phase 4 build
criterion: AC2
status: pass
first_pass: pass
source: model
evidence: Same build: 253 sequences. Phase 4 build (`git show ede9f88:mappings.yaml`) -> 211; 211 less ~n,~N = 209; no Phase 4 key missing and no carried-over value changed (~n ñ and ~N Ñ now from accents.yaml with the same values); ss ß, SS ẞ, ae æ, AE Æ, oe œ, OE Œ. Test: test_layered_build_with_accents asserts len == 253, seqs == owner_expected() (209) + accents, and those six pins.

### 3. Modifier characters in keys are backslash-escaped
expected: plutil JSON shows keys \^ and \~ under §, and \~ under n; no key anywhere is a bare ^ or ~; every ^ ~ $ @ # \ in a key is preceded by a backslash
criterion: AC3
status: pass
first_pass: pass
source: model
evidence: plutil JSON of the layered build: keys `\^` and `\~` under §, `\~` under n; no bare ^ or ~ key at any level; walking every key, no ^ ~ $ @ # outside a backslash escape (0 offenders). Test: test_layered_build_with_accents asserts {'\\^','\\~'} <= raw keys, '\\~' in raw['n'], and ESCAPED disjoint from all keys at every level.

### 4. Key-event probe types the accent leads
expected: The suite's AppKit probe, with CFFIXED_USER_HOME at a scratch dict, types § then 'e "U ,c ^o ~n `a ^O ~N ?? !! ^2 ~= =~ n~ *l and gets é Ü ç ô ñ à Ô Ñ ¿ ¡ ² ≈ ≈ ñ λ; a scratch-only sentinel types its value; ~/Library/KeyBindings is not read or written
criterion: AC4
status: pass
first_pass: pass
source: model
evidence: `pytest tests/test_key_events.py -v` -> test_leads_fire_when_typed PASSED: builds mappings.yaml + accents.yaml + a sentinel file (qz -> sentinel-5) into a tmp home, compiles tests/key_probe.swift, runs it with CFFIXED_USER_HOME=tmp home, asserts the 15 AC4 sequences type é Ü ç ô ñ à Ô Ñ ¿ ¡ ² ≈ ≈ ñ λ and qz types sentinel-5. ~/Library/KeyBindings file list, mtimes and sizes hashed before and after the run: identical (b08bf91e...); the probe writes only stdout/stderr.

### 5. Accent generator is reproducible
expected: Rerunning `python -m compose_build.accents` leaves accents.yaml byte-identical, and a test asserts the generator output equals the committed file
criterion: AC5
status: pass
first_pass: pass
source: model
evidence: `python -m compose_build.accents` -> exit 0; `cmp` against the pre-run copy -> byte-identical; `git status accents.yaml` clean. Test: tests/test_accents.py::test_generated_text_is_the_committed_file asserts accents.text() bytes == committed accents.yaml.

### 6. Accents type in a restarted TextEdit after install
expected: After `python -m compose_build.install mappings.yaml accents.yaml` and a TextEdit restart, §'e §"U §,c §^o §~n type é Ü ç ô ñ (human-verify: needs the owner typing in a restarted TextEdit)
criterion: AC6
status: skipped
first_pass: fail
source: model
cause: No automated check exists: whether TextEdit picks up the installed dict and types é Ü ç ô ñ for §'e §"U §,c §^o §~n can only be seen by the owner typing in a restarted TextEdit on this Mac, and the real install writes the owner's live ~/Library/KeyBindings. The AC4 key-event probe is the machine check of ACC-04 (D-09). Under the testing policy a person cannot certify a required item.
reason: Optional by the owner's decision of 2026-12-08 on Phase 3 AC5, carried forward for this criterion in Phase 5 CONTEXT D-09 (not asked again). The owner may still run it.

### 7. Suite passes with coverage over src/
expected: The test suite passes with at least 85% line and 85% branch coverage over src/
criterion: AC7
status: pass
first_pass: pass
source: model
evidence: `.venv/bin/python -m pytest --cov=src --cov-branch --cov-report=json` -> 67 passed; `node .github/cadence/coverage-report-check.mjs --format python --report coverage.json` -> lines 96.75% meets 85, branches 91.30% meets 85, exit 0 (HEAD f20eca7). Runs locally; CI enforcement unavailable (git.forge_provider unset), so not CI-verified.

### 8. Testing policy agrees with the workflow files
expected: `test-policy check` passes
status: skipped
first_pass: fail
source: model
cause: test-policy check returned policy-disagrees: git.forge_provider is unset, so the workflow files were not compared (enforcement: unavailable). Fix: name the forge (config.mjs set git.forge_provider=github, or /cad-config --testing).
fix: left open: the owner chose to leave git.forge_provider unset
reason: The owner decided this project has no GitHub remote or forge and verification runs locally (Phase 1, restated for Phases 2-4; Phase 5 CONTEXT flagged assumptions). The repo still has no remote (git remote: 0), so git.forge_provider stays unset and the workflow-file comparison does not apply. Recorded on that standing decision.

## Summary

total: 8
passed: 6
failed: 0
pending: 0
skipped: 2
blocked: 0
reworked: 2
