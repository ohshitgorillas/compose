"""python -m compose_build.restore

Puts the newest backup back as the live dict (D-03). Every backup stays, and the dict it replaces
is not saved, so running it twice gives the same result.
"""
import argparse
import sys

from . import live


def main(argv=None):
    argparse.ArgumentParser(prog="python -m compose_build.restore").parse_args(argv)
    backup = live.newest_backup()
    if backup is None:
        print(f"no backup to restore in {live.live_folder() / 'backups'}", file=sys.stderr)
        return 1
    live.replace_live(backup.read_bytes())
    print(f"restored {backup}")
    print(live.RESTART)
    return 0


if __name__ == "__main__":
    sys.exit(main())
