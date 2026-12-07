"""python -m compose_build OWNER_FILE [LOWER_FILE ...] [-o PATH]

The first file is the owner's; every later file is a lower layer (D-02). Without -o the dict goes
to build/DefaultKeyBinding.dict under the repo root, wherever the command is run from (D-07).
"""
import argparse
import os
import sys
import tempfile
from pathlib import Path

from .emit import build_tree, render
from .reader import read_file

# Repo root for the editable src/ install; tests patch this name.
REPO_ROOT = Path(__file__).resolve().parents[2]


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
        if args.output.resolve().is_relative_to(live):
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


def main(argv=None):
    args = _parse(argv)
    entries = [e for path in args.files for e in read_file(path)]
    _write_atomic(args.output, render(build_tree(entries)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
