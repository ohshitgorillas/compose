"""What install and restore share: the live folder, the backup names and the one-step replace.

The live folder is found from Path.home() inside each function, never held at import (D-07): a
path captured at import would name the owner's real folder in a test that sets HOME afterwards.
"""
import itertools
import os
import re
import tempfile
from pathlib import Path

LIVE_NAME = "DefaultKeyBinding.dict"
RESTART = "Quit and reopen apps to see the change."
# D-02's backup names: a local timestamp, then an optional -N suffix.
BACKUP = re.compile(r"DefaultKeyBinding-(\d{8}-\d{6})(?:-(\d+))?\.dict")


def live_folder():
    return Path.home() / "Library" / "KeyBindings"


def live_path():
    return live_folder() / LIVE_NAME


def back_up(data, stamp):
    """Save `data` as backups/DefaultKeyBinding-<stamp>.dict and return its path (D-02).

    The bytes go to a temporary file first, whose name restore never matches, and are linked to
    the final name only when complete. os.link fails if the name exists, so a backup is never
    overwritten, even by an install running at the same moment, and never seen half-written.
    A name already taken in the same second moves on to -2, then -3, and so on.
    """
    folder = live_folder() / "backups"
    folder.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".backup.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        for n in itertools.count(1):
            final = folder / f"DefaultKeyBinding-{stamp}{'' if n == 1 else f'-{n}'}.dict"
            try:
                os.link(tmp, final)
                return final
            except FileExistsError:
                continue
    finally:
        os.unlink(tmp)


def newest_backup():
    """The backup restore puts back (D-03): latest timestamp, then highest suffix as a number,
    where no suffix ranks as 1. Any other entry in backups/ is ignored. None when there is none."""
    folder = live_folder() / "backups"
    if not folder.is_dir():
        return None
    ranked = [
        (m[1], int(m[2] or 1), path)
        for path in folder.iterdir()
        if (m := BACKUP.fullmatch(path.name)) and path.is_file()
    ]
    return max(ranked)[2] if ranked else None


def replace_live(data):
    """Put `data` live in one step (D-06): the old dict or the new one, never a partial file."""
    folder = live_folder()
    folder.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".DefaultKeyBinding.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.replace(tmp, folder / LIVE_NAME)
    except BaseException:
        os.unlink(tmp)
        raise
