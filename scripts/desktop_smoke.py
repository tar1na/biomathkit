"""Exercise the staged wheel as a uv tool on macOS and native Windows."""

import hashlib
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def main(stage):
    (wheel,) = stage.glob("biomathkit-*-py3-none-any.whl")
    hashes = {
        Path(filename).name: checksum
        for checksum, filename in (
            line.split() for line in (stage / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
        )
    }
    assert hashlib.sha256(wheel.read_bytes()).hexdigest() == hashes[wheel.name]
    test = Path(__file__).with_name("installed.py").resolve()
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        tools = base / "tools"
        commands = base / "commands"
        env = dict(os.environ, UV_TOOL_DIR=str(tools), UV_TOOL_BIN_DIR=str(commands))
        env.pop("BIOMATHKIT_DATA_DIR", None)
        env.pop("SDK_DIR", None)
        subprocess.run(
            ["uv", "tool", "install", "--python", "3.13", "--with", "tzdata", f"{wheel}[api,mcp]"],
            env=env,
            cwd=base,
            check=True,
        )
        python = tools / "biomathkit" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        command = commands / ("biomathkit.exe" if os.name == "nt" else "biomathkit")
        subprocess.run([command, "verify"], cwd=base, env=env, check=True)
        subprocess.run([python, "-I", test, "api", "mcp"], cwd=base, env=env, check=True, timeout=180)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
