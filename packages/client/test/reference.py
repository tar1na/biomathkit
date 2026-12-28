"""Run the SDK against the local reference engine. All inputs are synthetic."""

import json
import os
import secrets
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

from biomathkit import REGISTRY, __version__, calculate
from examples.cases import CASES, MODES


def main():
    if not os.getenv("BIOMATHKIT_DATA_DIR"):
        raise SystemExit("Install the optional reference files and set BIOMATHKIT_DATA_DIR")
    assert set(CASES) == set(REGISTRY)
    fixtures = [(key, case[0]) for key, case in CASES.items()] + MODES
    examples = [dict(calculator=k, inputs=x, expected=calculate(k, **x)) for k, x in fixtures]
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    key = secrets.token_hex(32)
    env = {k: v for k, v in os.environ.items() if not k.startswith("BIOMATHKIT_")}
    exe = Path(sys.executable).with_name("biomathkit.exe" if os.name == "nt" else "biomathkit")
    server = subprocess.Popen(
        [exe, "serve", "--host", "127.0.0.1", "--port", str(port)],
        env=dict(
            env,
            BIOMATHKIT_API_KEYS=key,
            BIOMATHKIT_RATE_LIMIT="5000",
            BIOMATHKIT_LOG_LEVEL="WARNING",
            BIOMATHKIT_DATA_DIR=os.environ["BIOMATHKIT_DATA_DIR"],
        ),
    )
    try:
        for _ in range(300):
            if server.poll() is not None:
                raise RuntimeError("Reference server stopped early")
            try:
                with urlopen(url + "/ready", timeout=1) as r:
                    if json.load(r)["ready"]:
                        break
            except (URLError, TimeoutError):
                time.sleep(0.2)
        else:
            raise TimeoutError("Reference API did not become ready")
        subprocess.run(
            ["node", str(Path(__file__).with_name("integration.mjs"))],
            input=json.dumps(
                dict(baseUrl=url, apiKey=key, version=__version__, examples=examples), allow_nan=False
            ),
            text=True,
            env=env,
            check=True,
            timeout=240,
        )
    finally:
        server.terminate()
        server.wait(timeout=20)


if __name__ == "__main__":
    main()
