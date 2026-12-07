"""python -m compose_build OWNER_FILE [LOWER_FILE ...] [-o PATH]

The first file is the owner's; every later file is a lower layer (D-02). Without -o the dict goes
to build/DefaultKeyBinding.dict under the repo root, wherever the command is run from (D-07).
"""
import argparse
import os
import sys
import tempfile
from pathlib import Path

from .conflicts import owner_problems, resolve_layers
from .emit import build_tree, render
from .reader import read_file

# Repo root for the editable src/ install; tests patch this name.
REPO_ROOT = Path(__file__).resolve().parents[2]


def _inside(path, folder):
    """Whether `path` is `folder` or under it, compared case-insensitively: the default APFS volume
    is case-insensitive, so `~/library/keybindings` names the live folder too."""
    parts, prefix = [p.casefold() for p in path.parts], [p.casefold() for p in folder.parts]
    return parts[:len(prefix)] == prefix


def _parse(argv):
    parser = argparse.ArgumentParser(prog="python -m compose_build")
    parser.add_argument("files", nargs="+", help="mapping files, the owner's first")
    parser.add_argument("-o", dest="output", help="output path")
    args = parser.parse_args(argv)
    if args.output is None:
        args.output = REPO_ROOT / "build" / "DefaultKeyBinding.dict"
    else:
        args.output = Path(args.output).expanduser()
        live = (Path.home() / "Library" / "KeyBindings").resolve()
        if _inside(args.output.resolve(), live):
            parser.error(f"refusing to write inside {live}; this build never touches the live dict")
    return args


def _write_atomic(path, text):
    """Leave either the complete dict or nothing at `path`."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".DefaultKeyBinding.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(tmp, path)
    except BaseException:
        os.unlink(tmp)
        raise


def _remove_output(path):
    """A refused build leaves nothing at the output path, not even an earlier build's dict (D-05)."""
    if path.is_dir() and not path.is_symlink():
        print(f"{path}: output path is a directory; left in place", file=sys.stderr)
        return
    try:
        path.unlink()  # a symlink itself, never its target
    except FileNotFoundError:
        pass


def main(argv=None):
    args = _parse(argv)
    read = [read_file(path) for path in args.files]
    layers = [entries for entries, _ in read]
    # Malformed input in any file refuses the build, like a conflict in the owner's file.
    problems = [p for _, file_problems in read for p in file_problems] + owner_problems(layers[0])
    entries, notes = resolve_layers(layers)
    for line in problems + notes:
        print(line, file=sys.stderr)
    if problems:
        print(f"build refused: {len(problems)} problem(s)", file=sys.stderr)
        _remove_output(args.output)
        return 1
    _write_atomic(args.output, render(build_tree(entries)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
