---
status: testing
phase: 6
fields_version: 1
started: 2026-12-10
updated: 2026-12-10
---

## Items

### 1. Three-file build is clean and holds the 40 vowel tone letters
expected: `python -m compose_build mappings.yaml accents.yaml pinyin.yaml` exits 0; stderr is exactly 16 `merged duplicate` lines naming pinyin.yaml and accents.yaml, none with `dropped`; in plutil JSON with key escapes removed, `_ ' v `` ` `` over a e i o u A E I O U give the 40 macron/acute/caron/grave letters of D-03 (_a ā, va ǎ, vE Ě, `o ò)
criterion: AC1
status: pass
first_pass: pass
source: model
evidence: `python -m compose_build mappings.yaml accents.yaml pinyin.yaml -o three.dict` -> exit 0; stderr 16 lines, all 16 match `pinyin.yaml:<n>: merged duplicate ..., same as accents.yaml:<n>`, 0 contain `dropped`. `plutil -convert json`, keys unescaped and flattened under §: all 40 lead+vowel entries (_ ' v ` over aeiouAEIOU) equal a hand-written D-03 table, 0 mismatches (_a ā, va ǎ, vE Ě, `o ò); raw keys `_`, `v`, `'`, `` ` `` sit unescaped under § (HEAD 074c9a6). Test: tests/test_mappings.py::test_layered_build_with_pinyin PASSED, asserting the 16 notes and the full dict against a hand-written PINYIN_ROWS table.

### 2. ü tone letters sit under the v and V bases
expected: In that built dict, _v 'v vv `v give ǖ ǘ ǚ ǜ (U+01D6 U+01D8 U+01DA U+01DC) and _V 'V vV `V give Ǖ Ǘ Ǚ Ǜ (U+01D5 U+01D7 U+01D9 U+01DB)
criterion: AC2
status: pass
first_pass: pass
source: model
evidence: Same three-file build: _v ǖ U+01D6, 'v ǘ U+01D8, vv ǚ U+01DA, `v ǜ U+01DC, _V Ǖ U+01D5, 'V Ǘ U+01D7, vV Ǚ U+01D9, `V Ǜ U+01DB, checked against code points, 0 mismatches (HEAD 074c9a6). Test: test_layered_build_with_pinyin pins the ü/Ü column of PINYIN_ROWS.

### 3. Three-file dict holds 285 sequences with the 253 two-file values kept
expected: The three-file dict has exactly 285 sequences = the 253 of the two-file build + the 32 pinyin letters accents.yaml lacks; every one of the 253 keeps its value (_< ≤, _> ≥, 'e é); the two-file build still exits 0 with empty stderr and 253 sequences
criterion: AC3
status: pass
first_pass: pass
source: model
evidence: Three-file dict 285 sequences; `python -m compose_build mappings.yaml accents.yaml` -> exit 0, stderr 0 bytes, 253 sequences; every one of the 253 is present in the three-file dict with the same value (0 changed), 32 new keys; _< ≤, _> ≥, 'e é (HEAD 074c9a6). Tests: test_layered_build_with_pinyin asserts len 285, seqs == owner + accents + pinyin, and 32 pinyin keys not in accents; test_layered_build_with_accents (253, empty stderr) PASSED.

### 4. Key-event probe types the pinyin leads
expected: The suite's key-event check builds the three files plus a sentinel into a scratch CFFIXED_USER_HOME and types § then _a va vE vi vv vV _V 'v `v `V `i `o _< getting ā ǎ Ě ǐ ǚ Ǚ Ǖ ǘ ǜ Ǜ ì ò ≤; Phase 5 sequences keep their values; the sentinel types its value; ~/Library/KeyBindings is not read or written
criterion: AC4
status: pass
first_pass: pass
source: model
evidence: `pytest tests/test_key_events.py -v` -> test_leads_fire_when_typed PASSED: builds mappings.yaml accents.yaml pinyin.yaml + sentinel (qz -> sentinel-5) into a tmp home, asserts exit 0 and exactly 16 merge notes with no `dropped`, then types § + the 15 Phase 5 sequences and _a va vE vi vv vV _V 'v `v `V `i `o _< through tests/key_probe.swift with CFFIXED_USER_HOME=tmp home, asserting ā ǎ Ě ǐ ǚ Ǚ Ǖ ǘ ǜ Ǜ ì ò ≤, the Phase 5 values, and sentinel-5. ~/Library/KeyBindings listing (names, sizes, mtimes) hashed before and after: identical (2a19b1449a0e) (HEAD 074c9a6).

### 5. Pinyin generator is reproducible and refuses a non-composing pair
expected: Rerunning `python -m compose_build.pinyin` leaves pinyin.yaml byte-identical; a test asserts the generator output equals the committed file; a pair that does not compose to one code point makes the generator exit non-zero and leaves pinyin.yaml unchanged
criterion: AC5
status: pass
first_pass: pass
source: model
evidence: `python -m compose_build.pinyin` -> exit 0; `cmp` against the pre-run copy -> byte-identical; `git status pinyin.yaml` clean. Tests PASSED: test_generated_text_is_the_committed_file (pinyin.text() bytes == committed file), test_entry_point_writes_the_same_bytes_under_the_root, test_a_pair_that_does_not_compose_is_refused (adds a q + U+030C pair, main() returns 1, which `sys.exit` makes the exit status, stderr names 'q' and U+030C, existing file left as `old: file`) (HEAD 074c9a6).

### 6. Pinyin types in a restarted TextEdit after install
expected: After `python -m compose_build.install mappings.yaml accents.yaml pinyin.yaml` and a TextEdit restart, §vi §va §vv type ǐ ǎ ǚ so the owner can type nǐ hǎo and lǚ (human-verify: needs the owner typing in a restarted TextEdit)
criterion: AC6
status: skipped
first_pass: fail
source: model
cause: No automated check exists: whether TextEdit picks up the installed dict and types ǐ ǎ ǚ for §vi §va §vv can only be seen by the owner typing in a restarted TextEdit on this Mac, and the real install writes the owner's live ~/Library/KeyBindings. The AC4 key-event probe is the machine check (D-06, D-08). Under the testing policy a person cannot certify a required item.
reason: Optional by the owner's decision of 2026-12-08 on Phase 3 AC5, carried forward for this criterion in Phase 6 CONTEXT D-08 (not asked again). The owner may still run it.

### 7. Suite passes with coverage over src/
expected: The test suite passes with at least 85% line and 85% branch coverage over src/
criterion: AC7
status: pass
first_pass: pass
source: model
evidence: `.venv/bin/python -m pytest --cov=src --cov-branch --cov-report=json` -> 72 passed; `node .github/cadence/coverage-report-check.mjs --format python --report coverage.json` -> lines 96.67% meets 85, branches 90.63% meets 85, exit 0 (HEAD 074c9a6). Runs locally; CI enforcement unavailable (git.forge_provider unset), so not CI-verified.

### 8. Testing policy agrees with the workflow files
expected: `test-policy check` passes
status: skipped
first_pass: fail
source: model
cause: test-policy check returned policy-disagrees: git.forge_provider is unset, so the workflow files were not compared (enforcement: unavailable). Fix: name the forge (config.mjs set git.forge_provider=github, or /cad-config --testing).
reason: The owner decided this project has no code host and verification runs locally (PROJECT.md Context, Testing line: 'No code host is configured, so the CI gate cannot run yet; tests run locally'; recorded the same way in Phase 5 UAT item 8). The repo still has no remote (git remote: 0), so git.forge_provider stays unset and the workflow-file comparison does not apply. Recorded on that standing decision.

## Summary

total: 8
passed: 6
failed: 0
pending: 0
skipped: 2
blocked: 0
reworked: 2
