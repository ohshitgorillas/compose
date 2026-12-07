"""Read mapping files as typed: every key and value is the text written in the file (D-01).

YAML is composed to nodes with BaseLoader and never constructed, so a repeated key stays two
entries and no implicit typing turns `No` into false or `00` into 0.
"""
from dataclasses import dataclass

import yaml


@dataclass(frozen=True)
class Entry:
    seq: str
    value: str
    path: str
    line: int  # 1-based line of the key


def read_file(path):
    """Return every (key, value) pair of the file's root mapping, repeats included, in file order."""
    with open(path, encoding="utf-8") as f:
        root = yaml.compose(f, Loader=yaml.BaseLoader)
    return [
        Entry(key.value, value.value, str(path), key.start_mark.line + 1)
        for key, value in root.value
    ]
