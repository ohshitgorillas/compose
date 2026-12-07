"""Turn conflict-free sequences into DefaultKeyBinding.dict text (D-06).

The builder never resolves a collision: overwriting or merging a node silently is gen-compose's
defect (D-04), and resolution belongs to the conflict checks, which run first.
"""

ROOT_KEY = "§"


class CollisionError(ValueError):
    pass


def build_tree(entries):
    """Nest each entry one character per level under the Compose key, in first-appearance order."""
    top = {}
    for e in entries:
        if not e.seq:
            raise CollisionError("empty sequence would replace the whole Compose tree")
        node = top
        for i, ch in enumerate(e.seq[:-1]):
            child = node.setdefault(ch, {})
            if isinstance(child, str):
                raise CollisionError(f"{e.seq!r} collides with {e.seq[:i + 1]!r}")
            node = child
        if e.seq[-1] in node:
            raise CollisionError(f"{e.seq!r} collides with an existing sequence")
        node[e.seq[-1]] = e.value
    return {ROOT_KEY: top}


def _quote(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _render(node, depth, lines):
    pad = "  " * depth
    for key, child in node.items():
        if isinstance(child, str):
            lines.append(f'{pad}{_quote(key)} = ("insertText:", {_quote(child)});')
        else:
            lines.append(f"{pad}{_quote(key)} = {{")
            _render(child, depth + 1, lines)
            lines.append(f"{pad}}};")


def render(tree):
    lines = ["{"]
    _render(tree, 1, lines)
    lines.append("}")
    return "\n".join(lines) + "\n"
