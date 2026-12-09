from conftest import plutil_json, plutil_lint

MAPPINGS = r"""v1: 'a}b'
v2: 'x": y'
v3: 'say "hi"'
v4: 'back\slash'
'k"': quote
'k\': backslash
sh: 🤫
^2: ²
~n: ñ
n~: ñ
$x: dollar
"@x": at
"#x": hash
"""


def test_special_characters_round_trip(run, write_yaml, tmp_path):
    out = tmp_path / "out.dict"
    assert run(write_yaml("m.yaml", MAPPINGS), "-o", out)[0] == 0
    lint = plutil_lint(out)
    assert lint.returncode == 0 and lint.stdout.rstrip().endswith("OK")
    tree = plutil_json(out)["§"]
    assert {k: v[1] for k, v in tree["v"].items()} == {
        "1": "a}b", "2": 'x": y', "3": 'say "hi"', "4": "back\\slash",
    }
    # Keys are escaped at every level (phase 5 D-01); the backslash key is the two characters `\\`.
    assert tree["k"] == {'"': ["insertText:", "quote"], "\\\\": ["insertText:", "backslash"]}
    assert tree["s"]["h"] == ["insertText:", "🤫"]
    assert tree["\\^"]["2"] == ["insertText:", "²"]
    assert tree["\\~"]["n"] == ["insertText:", "ñ"]
    assert tree["n"]["\\~"] == ["insertText:", "ñ"]
    assert {k: tree[k]["x"][1] for k in ("\\$", "\\@", "\\#")} == {
        "\\$": "dollar", "\\@": "at", "\\#": "hash",
    }
    assert not {"^", "~", "$", "@", "#", "\\"} & tree.keys()


def test_sequences_keep_file_order(run, write_yaml, tmp_path):
    out = tmp_path / "out.dict"
    assert run(write_yaml("m.yaml", "b: 1\na: 2\n"), "-o", out)[0] == 0
    text = out.read_text(encoding="utf-8")
    assert text.index('"b" =') < text.index('"a" =')
