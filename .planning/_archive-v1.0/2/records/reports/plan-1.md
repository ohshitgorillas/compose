PLAN COMPLETE
Plan: .planning/phases/2/PLAN.md
Tasks: 5 of 5
| Task | Commit | Note |
|---|---|---|
| 1 - Delete the entries that leave the owner's file for good | 10070c4 | Build exits 1 with exactly the 9 predicted shadows; no duplicate, no upsilon; one `chi`; only `sob: 😭` matches joy/sob/upsilon. Per-task full suite not run (contract: one suite site); grep shows no test reads the live mappings.yaml. |
| 2 - Move the 13 clashing emoji to attic.yaml | 1d920de | Lines moved verbatim by script in baseline order under one header comment. Build exits 0 with empty stderr; plutil -lint OK; `grep -rn attic src .github pyproject.toml` empty; tests/test_mappings.py 3 passed. |
| 3 - Give the six blank values their real characters | f337124 | Literal characters, trailing comments kept. Raw-text scan exits 0; built dict shows × ≈ ≈ ≠ ≠ ẞ; tests/test_mappings.py 6 passed. |
| 4 - Refuse values that contain a private-use character | 2c3bd07 | Values only, in read_file; report `path:line: 'key' value holds private-use character U+XXXX, which renders blank`. Targeted tests 29 passed; baseline fixture build exits 1 naming lines 66, 71-74, 123 plus the 13 conflict lines, no output file. |
| 5 - Pin the built dict against the baseline | bf19f8c | Exact equality with a 185-sequence expectation built from the fixture; No/00/03 pinned. pytest with coverage 49 passed; coverage check lines 96.20%, branches 94.29%, exit 0. |
Deviations: none
Open items: none
Suite: .venv/bin/pytest (pyproject testpaths, workflow.test_command null) - 49 passed.
