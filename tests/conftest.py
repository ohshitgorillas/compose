import json
import shutil
import subprocess
from pathlib import Path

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


PROBE_SOURCE = Path(__file__).parent / "key_probe.swift"


@pytest.fixture(scope="session")
def key_probe(tmp_path_factory):
    """Path to tests/key_probe.swift compiled once per session, outside the repo (phase 5 D-03).
    The typing check never passes by skipping, so a missing or failing swiftc fails it."""
    swiftc = shutil.which("swiftc")
    if swiftc is None:
        pytest.fail("swiftc is not on PATH; the key-event check needs it (Xcode command line tools)")
    exe = tmp_path_factory.mktemp("key_probe") / "key_probe"
    try:
        done = subprocess.run([swiftc, "-O", str(PROBE_SOURCE), "-o", str(exe)],
                              capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        pytest.fail("compiling key_probe.swift timed out after 300 s")
    if done.returncode != 0:
        pytest.fail(f"compiling key_probe.swift failed:\n{done.stderr}")
    return exe
