"""Install optional references outside the checkout. Never runs at package installation or runtime."""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

from biomathkit.core import BUNDLED, MANIFEST, ROOT

RDA_SHA256 = "48061b8413a6a10703a3e37d829d65dcee4f7f60f2caff61cf367ba81e0ed095"


def inputs():
    for name, metadata in MANIFEST.items():
        urls = metadata["sources"]
        if name == "aap.json":
            yield "bp.rda", urls[0]
        elif name == "dri.json":
            yield from zip(("vitamins.html", "elements.html", "macronutrients.html"), urls, strict=True)
        elif name not in BUNDLED:
            yield urls[0].rsplit("/", 1)[-1], urls[0]


def prepare(source, target):
    if target.exists():
        raise FileExistsError("Choose a new private data directory")
    if ROOT.resolve() in target.resolve().parents:
        raise ValueError("Keep optional reference files outside the package")
    with tempfile.TemporaryDirectory() as work:
        staging = Path(work) / "references"
        staging.mkdir()
        if source is None:
            source = Path(work) / "raw"
            source.mkdir()
            for filename, url in inputs():
                for attempt in range(3):
                    try:
                        with urlopen(url, timeout=40) as response:
                            (source / filename).write_bytes(response.read(2_000_000))
                        break
                    except (URLError, TimeoutError):
                        if attempt == 2:
                            raise
                        time.sleep(2**attempt)
        if hashlib.sha256((source / "bp.rda").read_bytes()).hexdigest() != RDA_SHA256:
            raise ValueError("Unexpected pedbp archive")
        subprocess.run(
            [
                sys.executable,
                str(Path(__file__).with_name("import_tables.py")),
                str(source.resolve()),
                str(staging),
            ],
            check=True,
        )
        expected = {k: v for k, v in MANIFEST.items() if k not in BUNDLED}
        manifest = staging / "manifest.json"
        if json.loads(manifest.read_text()) != expected:
            raise ValueError("Reference data changed. No files installed.")
        manifest.unlink()
        shutil.copytree(staging, target)
        print(f"Verified {len(expected)} optional reference files")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--source", type=Path, help="Local directory of authorized original inputs")
    group.add_argument(
        "--download",
        action="store_true",
        help="Fetch directly from the publishers after checking your usage rights",
    )
    args = parser.parse_args()
    prepare(args.source, args.target)
