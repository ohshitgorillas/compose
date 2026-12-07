import json
import subprocess

import pytest

from compose_build import __main__ as cli


@pytest.fixture
def write_yaml(tmp_path):
    """Write YAML text to tmp_path/name and return the path."""
    def write(name, text):
        path = tmp_path / name
        path.write_text(text, encoding="utf-8")
        return path
    return write


@pytest.fixture
def run(capsys):
    """Run the command in-process; return (exit code, stdout, stderr)."""
    def run_(*argv):
        try:
            code = cli.main([str(a) for a in argv])
        except SystemExit as exc:
            code = exc.code
        out, err = capsys.readouterr()
        return code, out, err
    return run_


def plutil_json(path):
    """The dict as plutil parses it."""
    out = subprocess.run(
        ["plutil", "-convert", "json", "-o", "-", str(path)],
        check=True, capture_output=True,
    ).stdout
    return json.loads(out)


def plutil_lint(path):
    return subprocess.run(["plutil", "-lint", str(path)], capture_output=True, text=True)
