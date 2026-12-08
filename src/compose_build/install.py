"""python -m compose_build.install OWNER_FILE [LOWER_FILE ...]

Builds the dict from the files, as `python -m compose_build` does, and only if the build succeeds
saves the live dict to backups/ and puts the new one live (D-01, D-02). It takes no -o: the build
always writes its default output, never the live path, because a refused build deletes whatever
is at its output path.
"""
import argparse
import sys
from datetime import datetime

from . import __main__ as cli
from . import live

# The clock; tests patch this name to land two installs in the same second.
now = datetime.now


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m compose_build.install")
    parser.add_argument("files", nargs="+", help="mapping files, the owner's first")
    args = parser.parse_args(argv)
    # argparse puts every token after `--` into files; `-o PATH` there would reach the build.
    dashed = [f for f in args.files if f.startswith("-")]
    if dashed:
        parser.error(f"file names may not start with '-': {' '.join(dashed)}")

    code = cli.main(args.files)
    if code:
        return code  # the build has printed its problems; nothing live is touched
    built = (cli.REPO_ROOT / "build" / live.LIVE_NAME).read_bytes()

    current = live.live_path()
    if current.exists():
        stamp = now().strftime("%Y%m%d-%H%M%S")
        try:
            backup = live.back_up(current.read_bytes(), stamp)
        except FileExistsError:
            print(f"backup {live.backup_name(stamp)} already exists; live dict left as it is",
                  file=sys.stderr)
            return 1
        live.replace_live(built)
        print(f"backed up the live dict to {backup}")
    else:
        live.replace_live(built)
        print(f"no live dict at {current}; nothing to back up")
    print(live.RESTART)
    return 0


if __name__ == "__main__":
    sys.exit(main())
