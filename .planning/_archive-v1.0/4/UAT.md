---
status: testing
phase: 4
fields_version: 1
started: 2026-12-08
updated: 2026-12-09
---

## Items

### 1. Every Greek letter types as * plus its RFC 1345 lead
expected: python -m compose_build mappings.yaml exits 0 with empty stderr, and in the built dict (plutil -convert json) the 24 lower-case * leads give U+03B1-U+03C9 without U+03C2 and the 24 capital leads give U+0391-U+03A9 without U+03A2 (*y η, *h θ, *c ξ, *q ψ, *w ω, *W Ω)
criterion: AC1
status: pass
first_pass: pass
source: model
evidence: `python -m compose_build mappings.yaml -o new.dict` -> exit 0, stderr 0 bytes; `plutil -convert json`, flattened: 48 `*` keys; `*`+abgdezyhiklmncoprstufxqw == U+03B1-U+03C9 less U+03C2, capitals == U+0391-U+03A9 less U+03A2 -> True; *y η, *h θ, *c ξ, *q ψ, *w ω, *W Ω (0x3a9), *m μ (0x3bc). Test: tests/test_mappings.py::test_built_dict_is_the_baseline_less_what_left (expected from chr ranges, plus the six spot values) and the `built` fixture (code 0, err == '').

### 2. Nine names kept, 23 retired
expected: In the built dict eta, theta, Theta, xi, Xi, psi, Psi, omega, Omega insert η θ Θ ξ Ξ ψ Ψ ω Ω, and none of the 23 retired names of D-04 is a sequence
criterion: AC2
status: pass
first_pass: pass
source: model
evidence: Built dict: eta η, theta θ, Theta Θ, xi ξ, Xi Ξ, psi ψ, Psi Ψ, omega ω, Omega Ω all True; none of the 23 D-04 names is a sequence (True), and all 23 were present at f61632f. Test: test_built_dict_is_the_baseline_less_what_left deletes RETIRED_GREEK_NAMES (23) from the baseline and asserts the whole dict equal, so kept names carry their baseline values.

### 3. sum gives the summation sign, *S gives Greek Sigma
expected: In the built dict sum inserts U+2211, *S inserts U+03A3, and Sigma is not a sequence
criterion: AC3
status: pass
first_pass: pass
source: model
evidence: Built dict: sum -> 0x2211, *S -> 0x3a3, 'Sigma' not a sequence. Test: test_built_dict_is_the_baseline_less_what_left asserts sum == \u2211 and *S == \u03a3, and Sigma is in RETIRED_GREEK_NAMES.

### 4. Built dict is the f61632f set less 23 names plus 49 new
expected: The built dict holds exactly 211 sequences: the 185 built from mappings.yaml at f61632f, less the 23 D-04 names, plus the 48 * entries and sum, with every carried-over sequence keeping its value
criterion: AC4
status: pass
first_pass: pass
source: model
evidence: Built `git show f61632f:mappings.yaml` -> 185 sequences; HEAD build -> 211. HEAD dict == (f61632f dict less 23 D-04 names) + 48 `*` entries + sum -> True, so every carried-over sequence keeps its value. Test: test_built_dict_is_the_baseline_less_what_left asserts 185 -> 211 and full-dict equality.

### 5. An unquoted *a key refuses the build
expected: Building a mapping file with an unquoted *a key exits non-zero, leaves no file at the output path, and the report names the file and line
criterion: AC5
status: pass
first_pass: pass
source: model
evidence: File `# bad\n*a: α\n`: `python -m compose_build bad.yaml -o bad.dict` -> 'bad.yaml:2: not valid YAML: found undefined alias 'a'', 'build refused: 1 problem(s)', exit 1; bad.dict does not exist. Test: tests/test_malformed.py::test_malformed_shapes_are_reported case ('ok: 1\n*a: α\n', 2, 'not valid YAML') via refused(): code 1, no output file, no Traceback, file:line in stderr.

### 6. Live typing of §*l, §*W and §psi in TextEdit
expected: After python -m compose_build.install mappings.yaml and a TextEdit restart, typing §*l, §*W and §psi gives λ, Ω and ψ (human-verify: needs the owner typing in a restarted TextEdit)
criterion: AC6
status: skipped
first_pass: fail
source: model
cause: No automated check exists: whether TextEdit picks up the installed dict and turns §*l, §*W, §psi into λ, Ω, ψ can only be seen by the owner typing in a restarted TextEdit on this Mac, and the real install writes the owner's live ~/Library/KeyBindings. Under the testing policy a person cannot certify a required item.
reason: Optional by the owner's decision of 2026-12-08 on Phase 3 AC5, carried forward for this criterion in Phase 4 CONTEXT D-07 (no automated check exists under the testing policy). Not asked again; the owner may still run it.

### 7. Suite passes with coverage over 85%
expected: The test suite passes with at least 85% line and 85% branch coverage over src/
criterion: AC7
status: pass
first_pass: pass
source: model
evidence: `.venv/bin/python -m pytest --cov=src --cov-branch --cov-report=json` -> 61 passed; `node .github/cadence/coverage-report-check.mjs --format python --report coverage.json` -> lines 96.69% meets 85, branches 91.86% meets 85, exit 0 (HEAD ede9f88). Runs locally; CI enforcement unavailable (git.forge_provider unset), so not CI-verified.

### 8. Testing policy agrees with the workflow files
expected: `test-policy check` passes
status: skipped
first_pass: fail
source: model
cause: test-policy check returned policy-disagrees: git.forge_provider is unset, so the workflow files were not compared (enforcement: unavailable). Fix: name the forge (config.mjs set git.forge_provider=github, or /cad-config --testing).
fix: left open: the owner chose to leave git.forge_provider unset
reason: The owner decided this project has no GitHub remote or forge and verification runs locally (Phase 1: "I'm not creating shit on github, work locally"; restated for Phases 2 and 3). This repo still has no remote, so git.forge_provider stays unset and the workflow-file comparison does not apply. Recorded on that standing decision.

## Summary

total: 8
passed: 6
failed: 0
pending: 0
skipped: 2
blocked: 0
reworked: 2
