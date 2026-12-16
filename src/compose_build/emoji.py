"""python -m compose_build.emoji

Write docs/emoji.html under the repo root, wherever the command is run from: a one-page printed
cheat sheet of the emoji in mappings.yaml. The emoji are everything after the file's last `# emoji`
comment, and each comment under it starts a group (`# faces`, `# animals`); entries before the first such
comment form a group named Emoji, and a group with no entries is left out. A space in a sequence prints as `␣`, since a trailing space cannot be seen on paper.
A file the reader rejects, or one with no emoji section, refuses the run and leaves the sheet as it
was.
"""
import html
import sys

from .__main__ import REPO_ROOT
from .reader import read_file

MARKER = "# emoji"
SPACE = "␣"

HEAD = """\
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Compose emoji cheat sheet</title>
<style>
@page { size: letter portrait; margin: 0.4in; }
* { box-sizing: border-box; }
html { background: #d9d9d6; }
body { margin: 0; font: 9.5pt/1.3 -apple-system, "Helvetica Neue", sans-serif; color: #1d1d1f; }
.page { width: 8.5in; min-height: 11in; margin: 0.3in auto; padding: 0.4in; background: #fff; box-shadow: 0 1px 6px rgba(0,0,0,.2); }
@media print { html { background: none; } .page { margin: 0; padding: 0; width: auto; min-height: 0; box-shadow: none; } }
header { display: flex; justify-content: space-between; align-items: baseline; border-bottom: 2px solid #1d1d1f; padding-bottom: 4px; margin-bottom: 10px; }
h1 { font-size: 15pt; margin: 0; }
header p { margin: 0; color: #555; }
h2 { font-size: 9pt; text-transform: uppercase; letter-spacing: .06em; color: #555; margin: 0 0 4px; border-bottom: 1px solid #ccc; }
kbd { font: 10pt/1 "SF Mono", Menlo, monospace; background: #f0f0ee; border: 1px solid #d0d0cc; border-radius: 3px; padding: 2px 5px; white-space: pre; }
section { break-inside: avoid; margin-bottom: 11px; }
.grid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 5px 8px; }
.e { display: flex; align-items: center; gap: 7px; }
.e span { font: 17pt/1 "Apple Color Emoji", sans-serif; width: 26px; text-align: center; }
.note { margin: 0; font-size: 8.5pt; color: #555; }
</style></head><body><div class="page">
<header><h1>Compose emoji cheat sheet</h1><p>Press <kbd>§</kbd>, then type the sequence.</p></header>
"""
SPACE_NOTE = f'<p class="note"><kbd>{SPACE}</kbd> is the space bar.</p>\n'
TAIL = "</div>\n</body></html>\n"


class NoEmoji(Exception):
    pass


def groups(path):
    """[(group name, [(sequence, emoji), ...]), ...] in file order, empty groups left out."""
    entries, problems = read_file(path)
    if problems:
        raise NoEmoji("\n".join(problems))
    lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines()]
    if MARKER not in lines:
        raise NoEmoji(f"{path}: no `{MARKER}` comment, so no emoji section")
    start = len(lines) - lines[::-1].index(MARKER)  # 1-based line of the last marker
    headings = [(n, text[1:].strip()) for n, text in enumerate(lines, 1) if n >= start and text.startswith("#")]
    found = []
    for n, name in headings:
        later = [m for m, _ in headings if m > n]
        end = later[0] if later else len(lines) + 1
        rows = [(e.seq, e.value) for e in entries if n < e.line < end]
        if rows:
            found.append((name, rows))
    if not found:
        raise NoEmoji(f"{path}: nothing under `{MARKER}`")
    return found


def _cell(seq, value):
    seq_attr, out = html.escape(seq, quote=True), html.escape(value, quote=True)
    shown = html.escape(seq.replace(" ", SPACE))
    return f'<div class="e"><span>{out}</span><kbd data-seq="{seq_attr}" data-out="{out}">{shown}</kbd></div>'


def text(found):
    parts = [HEAD]
    for name, rows in found:
        cells = "".join(_cell(seq, value) for seq, value in rows)
        parts.append(f'<section><h2>{html.escape(name.capitalize())}</h2><div class="grid">{cells}</div></section>\n')
    if any(" " in seq for _, rows in found for seq, _ in rows):
        parts.append(SPACE_NOTE)
    parts.append(TAIL)
    return "".join(parts)


def main():
    try:
        out = text(groups(REPO_ROOT / "mappings.yaml"))
    except NoEmoji as exc:
        print(f"docs/emoji.html not written: {exc}", file=sys.stderr)
        return 1
    (REPO_ROOT / "docs" / "emoji.html").write_bytes(out.encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
