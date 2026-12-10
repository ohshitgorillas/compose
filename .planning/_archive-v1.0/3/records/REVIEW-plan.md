{ "findings": [
  { "file": ".planning/phases/3/PLAN.md",
    "line": 47,
    "severity": "low",
    "claim": "Task 1 forwards install's positional file list to compose_build.__main__.main unchanged, and argparse puts tokens that follow `--` into that list, so `-o` can still reach the build's parser and D-01's 'only a successful build of these files reaches the live folder' can be bypassed.",
    "failure_scenario": "Reproduced with argparse: a parser with only `files nargs='+'` parses ['a.yaml','--','-o','/x'] as files=['a.yaml','-o','/x']. Install then calls main(['a.yaml','-o','/x']). The build writes to /x and exits 0, and install copies whatever stale or missing REPO_ROOT/build/DefaultKeyBinding.dict exists over the live dict (or crashes after the backup). That is the stale-build install D-01 rejected. The live path itself stays guarded by _parse, so the impact is limited to a stale dict going live after a deliberate `--`."
  }
] }
