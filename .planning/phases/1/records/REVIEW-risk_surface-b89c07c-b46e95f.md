{ "findings": [
    { "file": "src/compose_build/conflicts.py",
      "line": 16,
      "severity": "medium",
      "claim": "owner_problems tells duplicate keys apart only by line number, so two identical keys on the same line of the owner's file (a YAML flow mapping) are never reported as a duplicate. That breaks BLD-02 and BLD-04, and the build crashes in build_tree instead of refusing.",
      "failure_scenario": "Owner file `{a: x, a: y}`, run with -o pointing at a path that holds an earlier dict. The reader keeps both entries on line 1, so `others = [n for n in lines[e.seq] if n != e.line]` is empty and no problem is listed. resolve_layers keeps both owner entries, and emit.build_tree raises `CollisionError: 'a' collides with an existing sequence` as an uncaught traceback (reproduced). No problem list is printed, and _remove_output never runs, so the earlier dict stays at the output path. tests/test_malformed.py:13 and PLAN AC3 expect a refused build to leave no file there."
    },
    { "file": "src/compose_build/__main__.py",
      "line": 30,
      "severity": "medium",
      "claim": "The guard that keeps the build out of ~/Library/KeyBindings compares paths case-sensitively, but the default APFS volume is case-insensitive. A differently cased -o path gets past the guard, and the build then writes or deletes the live dict, against D-07.",
      "failure_scenario": "`python -m compose_build mappings.yaml -o ~/library/keybindings/DefaultKeyBinding.dict`. Path.resolve() keeps the typed case, so is_relative_to(live) is False. On this Mac `~/library/keybindings` and `~/Library/KeyBindings` are the same inode (818280). Today's mappings.yaml is refused by design, so main() calls _remove_output, which unlinks the live dict, and Phase 3's backup does not exist yet. Reproduced with HOME set to a scratch directory holding a fake Library/KeyBindings/DefaultKeyBinding.dict: the build printed 'build refused: 13 problem(s)' and the fake live dict was gone. A build that succeeds instead replaces the live dict through os.replace."
    },
    { "file": "src/compose_build/reader.py",
      "line": 42,
      "severity": "medium",
      "claim": "Text that is not valid UTF-8 escapes as an uncaught exception instead of being reported with file and line (D-08), and the earlier dict at the output path is left in place. This covers a file that does not decode as UTF-8 and a YAML escape that produces surrogate code points, including the JSON-style escaped emoji.",
      "failure_scenario": "(1) A mapping file containing byte 0xFF, for example one saved as Latin-1. open(..., encoding='utf-8') raises UnicodeDecodeError, which is not a yaml.YAMLError, so `except yaml.YAMLError` misses it and the traceback names neither the file nor the line. (2) `joy: \"\\uD83D\\uDE02\"`, or a lone `\"\\uD800\"`. PyYAML keeps the two escapes as separate surrogates, the reader accepts them, and _write_atomic raises UnicodeEncodeError: surrogates not allowed. All three were reproduced. Each exits 1 with a traceback and no problem list, and a dict from an earlier build at -o is still there afterwards, unlike the refusal path that tests/test_malformed.py:13 asserts."
    },
    { "file": "src/compose_build/reader.py",
      "line": 58,
      "severity": "low",
      "claim": "An empty key is not rejected. PLAN.md:182 assumes owner_problems always reports it as a shadow, but that only happens when the owner's file has another key. When the empty key is the only kept entry, build_tree raises an uncaught CollisionError.",
      "failure_scenario": "An owner file containing only `\"\": x`, or an owner file `{}` followed by a lower file with `\"\": x`. Neither produces a problem, the empty-sequence entry is kept, and emit.build_tree raises `CollisionError: empty sequence would replace the whole Compose tree` as a traceback with no file or line (both reproduced). The earlier dict at the output path is not removed."
    }
  ] }
