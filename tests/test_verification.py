"""Verification output must distinguish installed, absent and corrupt tables."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from biomathkit import REGISTRY
from biomathkit.core import BUNDLED, MANIFEST


def verify(directory):
    env = os.environ.copy()
    if directory is None:
        env.pop("BIOMATHKIT_DATA_DIR", None)
    else:
        env["BIOMATHKIT_DATA_DIR"] = str(directory)
    return subprocess.run(
        [Path(sys.executable).with_name("biomathkit"), "verify"], env=env, capture_output=True, text=True
    )


def test_fresh_install():
    result = verify(None)
    assert result.returncode == 0
    assert result.stdout.splitlines() == [
        f"{len(REGISTRY)} calculation contracts verified",
        f"{len(BUNDLED)}/{len(BUNDLED)} bundled datasets verified",
        f"{len(MANIFEST) - len(BUNDLED)} optional datasets available for installation",
    ]


def test_partial_complete_and_corrupt(tmp_path):
    source = os.getenv("BIOMATHKIT_DATA_DIR")
    if not source:
        pytest.skip("Optional reference fixtures required")
    files = sorted(MANIFEST.keys() - BUNDLED)
    for name in files[:-1]:
        (tmp_path / name).write_bytes((Path(source) / name).read_bytes())
    partial = verify(tmp_path)
    assert partial.returncode == 0
    assert partial.stdout.splitlines()[-2:] == [
        "10/11 optional datasets verified",
        "1 optional dataset available for installation",
    ]
    (tmp_path / files[-1]).write_bytes((Path(source) / files[-1]).read_bytes())
    full = verify(tmp_path)
    assert full.returncode == 0
    assert full.stdout.splitlines()[-1] == "11/11 optional datasets verified"
    (tmp_path / files[-1]).write_text("{}")
    corrupt = verify(tmp_path)
    assert corrupt.returncode and not corrupt.stdout
    assert "integrity check failed" in corrupt.stderr and files[-1] in corrupt.stderr


def test_tour_output(capsys):
    """Run the tour with the local installation and compare its checked-in outputs."""
    import json

    from biomathkit import __version__

    notebook = json.loads(Path("examples/biomathkit-tour.ipynb").read_text())
    context = {"__name__": "__main__"}
    for cell in notebook["cells"]:
        if cell["cell_type"] == "code":
            source = "".join(cell["source"])
            if cell["id"] == "setup":
                assert f'version = "{__version__}"' in source
            exec(compile(source, cell["id"], "exec"), context)
            assert capsys.readouterr().out == "".join(
                "".join(o["text"]) for o in cell["outputs"] if o.get("name") == "stdout"
            )
