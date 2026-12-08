"""What install and restore share: the live folder, the backup names and the one-step replace.

The live folder is found from Path.home() inside each function, never held at import (D-07): a
path captured at import would name the owner's real folder in a test that sets HOME afterwards.
"""
import os
import re
import tempfile
from pathlib import Path

LIVE_NAME = "DefaultKeyBinding.dict"
RESTART = "Quit and reopen apps to see the change."


def live_folder():
    return Path.home() / "Library" / "KeyBindings"


def live_path():
    return live_folder() / LIVE_NAME


def backup_name(stamp):
    return f"DefaultKeyBinding-{stamp}.dict"


def back_up(data, stamp):
    """Save `data` as backups/DefaultKeyBinding-<stamp>.dict and return its path (D-02).

    The bytes go to a temporary file first, whose name restore never matches, and are linked to
    the final name only when complete: os.link fails if the name exists, so a backup is never
    overwritten and never seen half-written.
    """
    folder = live_folder() / "backups"
    folder.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".backup.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        final = folder / backup_name(stamp)
        os.link(tmp, final)
        return final
    finally:
        os.unlink(tmp)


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
