"""Find every sequence the dict could not make typable.

DefaultKeyBinding.dict has no timeout, so a sequence that is a proper prefix of another fires
first and the longer one is dead; two entries with one sequence cannot both exist.
"""
from collections import defaultdict


def owner_problems(entries):
    """Every duplicate and every prefix shadow among the owner's entries, one message each (D-05)."""
    problems = []
    # Keyed by position, not line: two keys on one line (`{a: x, a: y}`) are still a duplicate.
    seen = defaultdict(list)
    for i, e in enumerate(entries):
        seen[e.seq].append((i, e.line))
    for i, e in enumerate(entries):
        others = [n for j, n in seen[e.seq] if j != i]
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
    """Take lower-file entries in precedence order and keep each one only if it is still typable.

    The owner's file wins every conflict (D-02, BLD-03). Among lower files the earlier file wins,
    and within one file the earlier line (D-03). Each entry is checked only against entries
    already kept, so a dropped entry never causes a further drop. An entry with the same sequence
    and value as a kept lower entry is a merged duplicate, not a drop; one matching an owner entry
    is still dropped.

    Returns the entries to build, owner's first, and one report line per drop or merge.
    """
    owner = layers[0]
    kept, notes = list(owner), []
    for layer in layers[1:]:
        for e in layer:
            at, hit = next(
                ((i, k) for i, k in enumerate(kept) if _conflict(k.seq, e.seq)), (None, None)
            )
            if hit is None:
                kept.append(e)
            elif at >= len(owner) and hit.seq == e.seq and hit.value == e.value:
                notes.append(
                    f"{e.path}:{e.line}: merged duplicate {e.seq!r}, same as {hit.path}:{hit.line}"
                )
            else:
                notes.append(
                    f"{e.path}:{e.line}: dropped {e.seq!r}, conflicts with {hit.seq!r} "
                    f"at {hit.path}:{hit.line}"
                )
    return kept, notes
