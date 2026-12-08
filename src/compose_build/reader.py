"""Read mapping files as typed: every key and value is the text written in the file (D-01).

YAML is composed to nodes with BaseLoader and never constructed, so a repeated key stays two
entries and no implicit typing turns `No` into false or `00` into 0. Anything that is not one
flat mapping of text to non-empty text is reported with its file and line, never dropped or
written as `None` (D-08).
"""
from dataclasses import dataclass

import yaml

TEXT = "tag:yaml.org,2002:str"


@dataclass(frozen=True)
class Entry:
    seq: str
    value: str
    path: str
    line: int  # 1-based line of the key


def _kind(node):
    return type(node).__name__.removesuffix("Node").lower()


def _not_text(node):
    """Why `node` is not plain text, or None when it is."""
    if not isinstance(node, yaml.ScalarNode):
        return f"is a {_kind(node)}, expected text"
    if node.tag != TEXT:
        return f"has tag {node.tag}, expected text"
    if any("\ud800" <= ch <= "\udfff" for ch in node.value):
        return "holds a surrogate escape, which is not a character"
    return None


def _private_use(text):
    """The first private-use code point in `text`, as `U+XXXX`, or None. Such a character
    renders blank on the owner's machine, so a value holding one is malformed input (D-02)."""
    for ch in text:
        cp = ord(ch)
        if 0xE000 <= cp <= 0xF8FF or 0xF0000 <= cp <= 0xFFFFD or 0x100000 <= cp <= 0x10FFFD:
            return f"U+{cp:04X}"
    return None


def read_file(path):
    """Return (entries, problems): every pair of the file's root mapping, repeats included, in
    file order, and one message per malformed part."""
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError as exc:
        return [], [f"{path}: cannot read: {exc.strerror or exc}"]
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        line = data[:exc.start].count(b"\n") + 1
        return [], [f"{path}:{line}: not UTF-8 (byte 0x{data[exc.start]:02x})"]
    try:
        docs = list(yaml.compose_all(text, Loader=yaml.BaseLoader))
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        line = mark.line + 1 if mark else 1
        return [], [f"{path}:{line}: not valid YAML: {getattr(exc, 'problem', None) or exc}"]
    if not docs:
        return [], [f"{path}:1: empty file, expected one mapping"]
    if len(docs) > 1:
        return [], [f"{path}:{docs[1].start_mark.line + 1}: more than one YAML document"]
    root = docs[0]
    if not isinstance(root, yaml.MappingNode):
        return [], [f"{path}:{root.start_mark.line + 1}: root is a {_kind(root)}, expected a mapping"]
    entries, problems = [], []
    for key, value in root.value:
        line = key.start_mark.line + 1
        bad = [f"key {why}" for why in [_not_text(key)] if why]
        bad += [f"value {why}" for why in [_not_text(value)] if why]
        if not bad and value.value == "":
            bad.append("value is empty")
        if not bad and (cp := _private_use(value.value)):
            bad.append(f"value holds private-use character {cp}, which renders blank")
        if bad:
            name = repr(key.value) if isinstance(key, yaml.ScalarNode) else "entry"
            problems += [f"{path}:{line}: {name} {why}" for why in bad]
        else:
            entries.append(Entry(key.value, value.value, str(path), line))
    return entries, problems
