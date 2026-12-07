"""Find every sequence the dict could not make typable.

DefaultKeyBinding.dict has no timeout, so a sequence that is a proper prefix of another fires
first and the longer one is dead; two entries with one sequence cannot both exist.
"""
from collections import defaultdict


def owner_problems(entries):
    """Every duplicate and every prefix shadow among the owner's entries, one message each (D-05)."""
    problems = []
    lines = defaultdict(list)
    for e in entries:
        lines[e.seq].append(e.line)
    for e in entries:
        others = [n for n in lines[e.seq] if n != e.line]
        if others:
            also = ", ".join(str(n) for n in others)
            problems.append(f"{e.path}:{e.line}: duplicate {e.seq!r}, also at line {also}")
    for short in entries:
        for long in entries:
            if len(short.seq) < len(long.seq) and long.seq.startswith(short.seq):
                problems.append(
                    f"{short.path}:{short.line}: {short.seq!r} shadows {long.seq!r} at line {long.line}"
                )
    return problems


def _conflict(a, b):
    """Same sequence, or one a proper prefix of the other: both cannot be typable."""
    return a.startswith(b) or b.startswith(a)


def resolve_layers(layers):
    """Drop every lower-file entry that conflicts with the owner's file (D-02, BLD-03).

    Returns the entries to build, owner's first, and one report line per drop.
    """
    owner = layers[0]
    kept, notes = list(owner), []
    for layer in layers[1:]:
        for e in layer:
            hit = next((k for k in owner if _conflict(k.seq, e.seq)), None)
            if hit is None:
                kept.append(e)
            else:
                notes.append(
                    f"{e.path}:{e.line}: dropped {e.seq!r}, conflicts with {hit.seq!r} "
                    f"at {hit.path}:{hit.line}"
                )
    return kept, notes
